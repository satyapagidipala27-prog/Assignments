import copy
import json
import shutil
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import CHECKPOINTS_PATH, LEGACY_DATABASE_PATH, TASKS_JSON_PATH


class JsonTaskStore:
    """Store task state and checkpoints in local JSON files."""

    def __init__(
        self,
        database_path: str | Path | None = None,
        tasks_path: str | Path | None = None,
        checkpoints_path: str | Path | None = None,
    ):
        should_migrate = database_path is not None or tasks_path is None
        legacy_source = Path(database_path) if database_path is not None else LEGACY_DATABASE_PATH
        if tasks_path is not None:
            self.tasks_path = Path(tasks_path)
        elif database_path is not None:
            if legacy_source.suffix.lower() in {".db", ".sqlite", ".sqlite3"}:
                self.tasks_path = legacy_source.with_suffix(".json")
            else:
                self.tasks_path = legacy_source
        else:
            self.tasks_path = TASKS_JSON_PATH

        self.checkpoints_path = (
            Path(checkpoints_path)
            if checkpoints_path is not None
            else (
                CHECKPOINTS_PATH
                if tasks_path is None and database_path is None
                else self.tasks_path.parent / "checkpoints"
            )
        )
        self.tasks_path.parent.mkdir(parents=True, exist_ok=True)
        self.checkpoints_path.mkdir(parents=True, exist_ok=True)

        self._initialize()
        if should_migrate and legacy_source.suffix.lower() in {".db", ".sqlite", ".sqlite3"}:
            self._migrate_sqlite(legacy_source)

    def _utc_now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _quarantine(self, path: Path) -> None:
        if not path.exists():
            return
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        quarantine = path.with_name(f"{path.name}.corrupt-{timestamp}")
        try:
            path.replace(quarantine)
        except OSError:
            return

    def _atomic_write_json(self, path: Path, data: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=path.parent,
                prefix=f".{path.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporary:
                json.dump(data, temporary, indent=2, ensure_ascii=False, default=str)
                temporary.flush()
                temporary_path = Path(temporary.name)
            temporary_path.replace(path)
        finally:
            if temporary_path is not None and temporary_path.exists():
                temporary_path.unlink()

    def _initialize(self) -> None:
        if not self.tasks_path.exists():
            self._atomic_write_json(self.tasks_path, {})
            return
        if self.tasks_path.stat().st_size == 0:
            self._quarantine(self.tasks_path)
            self._atomic_write_json(self.tasks_path, {})
            return
        try:
            with self.tasks_path.open("r", encoding="utf-8") as source:
                data = json.load(source)
            if not isinstance(data, dict):
                raise ValueError("tasks.json must contain a JSON object")
        except (json.JSONDecodeError, OSError, ValueError):
            self._quarantine(self.tasks_path)
            self._atomic_write_json(self.tasks_path, {})

    def _load_tasks(self) -> dict[str, dict[str, Any]]:
        self._initialize()
        try:
            with self.tasks_path.open("r", encoding="utf-8") as source:
                data = json.load(source)
            return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError):
            self._quarantine(self.tasks_path)
            self._atomic_write_json(self.tasks_path, {})
            return {}

    def _backup_legacy_database(self, source: Path) -> Path:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        backup = source.with_name(f"{source.name}.backup-{timestamp}")
        shutil.copy2(source, backup)
        return backup

    def _migrate_sqlite(self, source: Path) -> None:
        if not source.exists() or source.resolve() == self.tasks_path.resolve():
            return
        marker = source.with_name(f"{source.name}.migration-complete")
        if marker.exists():
            return

        try:
            connection = sqlite3.connect(source)
            table = connection.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='tasks'"
            ).fetchone()
            if not table:
                connection.close()
                return
            rows = connection.execute("SELECT * FROM tasks").fetchall()
            columns = [column[1] for column in connection.execute("PRAGMA table_info(tasks)").fetchall()]
            connection.close()
        except sqlite3.Error:
            return

        if not rows:
            return

        backup = self._backup_legacy_database(source)
        tasks = self._load_tasks()
        for values in rows:
            row = dict(zip(columns, values))
            task_id = str(row.get("task_id", "")).strip()
            if not task_id:
                continue
            existing = tasks.get(task_id, {})
            state = copy.deepcopy(existing)
            state.setdefault("task_id", task_id)
            state.setdefault("user_request", row.get("user_request", ""))
            state.setdefault("status", row.get("status", "pending"))
            for key, value in (
                ("progress", row.get("progress")),
                ("selected_tools", row.get("selected_tools")),
                ("tool_results", row.get("tool_results")),
                ("retry_counts", row.get("retry_counts")),
                ("pending_approval", row.get("pending_approval")),
                ("approval_decision", row.get("approval_decision")),
                ("final_response", row.get("final_response")),
            ):
                if state.get(key) in (None, "", [], {}):
                    state[key] = self._deserialize_json_value(value)

            now = self._utc_now()
            state.setdefault("execution_step", "migrated")
            state.setdefault("created_at", now)
            state["updated_at"] = now
            state.setdefault("timestamps", {"created": now, "updated": now})
            state.setdefault("original_request", state.get("user_request", ""))
            tasks[task_id] = state
            self._atomic_write_json(
                self.checkpoints_path / f"{task_id}.json",
                copy.deepcopy(state),
            )

        self._atomic_write_json(self.tasks_path, tasks)
        marker.write_text(
            json.dumps({
                "migrated_at": self._utc_now(),
                "backup": str(backup),
                "task_count": len(tasks),
            }),
            encoding="utf-8",
        )

    def _deserialize_json_value(self, value: Any) -> Any:
        if not isinstance(value, str):
            return value
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value

    def save_task(self, state: dict[str, Any]) -> None:
        task_id = str(state["task_id"])
        now = self._utc_now()
        saved = copy.deepcopy(state)
        saved.setdefault("original_request", saved.get("user_request", ""))
        timestamps = saved.setdefault("timestamps", {})
        timestamps.setdefault("created", now)
        timestamps["updated"] = now
        saved.setdefault("created_at", timestamps["created"])
        saved["updated_at"] = now
        saved.setdefault("execution_step", "planning")

        tasks = self._load_tasks()
        tasks[task_id] = saved
        self._atomic_write_json(self.tasks_path, tasks)
        self._atomic_write_json(
            self.checkpoints_path / f"{task_id}.json",
            copy.deepcopy(saved),
        )

    def load_task(self, task_id: str) -> dict[str, Any] | None:
        task = self._load_tasks().get(str(task_id))
        return copy.deepcopy(task) if isinstance(task, dict) else None

    def list_tasks(self) -> list[dict[str, Any]]:
        tasks = self._load_tasks()
        return [copy.deepcopy(task) for task in tasks.values() if isinstance(task, dict)]


# Backwards-compatible name for existing test fixtures and callers.
TaskDatabase = JsonTaskStore
