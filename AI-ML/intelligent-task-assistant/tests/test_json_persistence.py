import json
import sqlite3

from app.persistence.database import TaskDatabase


def base_state(task_id: str) -> dict:
    return {
        "task_id": task_id,
        "user_request": "add 2 and 3",
        "status": "running",
        "execution_step": "planning",
        "progress": ["Task created"],
        "selected_tools": ["calculator_tool"],
        "tool_results": [],
        "retry_counts": {},
        "pending_approval": None,
        "approval_decision": None,
        "final_response": None,
    }


def test_json_persistence_creates_tasks_and_checkpoint(tmp_path):
    store = TaskDatabase(tasks_path=tmp_path / "tasks.json", checkpoints_path=tmp_path / "checkpoints")
    store.save_task(base_state("task-1"))
    assert (tmp_path / "tasks.json").exists()
    assert (tmp_path / "checkpoints" / "task-1.json").exists()


def test_json_persistence_loads_after_new_store_instance(tmp_path):
    paths = (tmp_path / "tasks.json", tmp_path / "checkpoints")
    first = TaskDatabase(tasks_path=paths[0], checkpoints_path=paths[1])
    first.save_task(base_state("task-2"))
    restarted = TaskDatabase(tasks_path=paths[0], checkpoints_path=paths[1])
    loaded = restarted.load_task("task-2")
    assert loaded is not None
    assert loaded["user_request"] == "add 2 and 3"
    assert loaded["original_request"] == "add 2 and 3"


def test_json_persistence_handles_missing_file(tmp_path):
    tasks_path = tmp_path / "missing.json"
    store = TaskDatabase(tasks_path=tasks_path, checkpoints_path=tmp_path / "checkpoints")
    assert tasks_path.exists()
    assert store.load_task("unknown") is None


def test_json_persistence_recovers_empty_file(tmp_path):
    tasks_path = tmp_path / "empty.json"
    tasks_path.write_text("", encoding="utf-8")
    store = TaskDatabase(tasks_path=tasks_path, checkpoints_path=tmp_path / "checkpoints")
    assert json.loads(tasks_path.read_text(encoding="utf-8")) == {}


def test_json_persistence_quarantines_corrupted_file(tmp_path):
    tasks_path = tmp_path / "corrupt.json"
    tasks_path.write_text("{not valid json", encoding="utf-8")
    store = TaskDatabase(tasks_path=tasks_path, checkpoints_path=tmp_path / "checkpoints")
    assert json.loads(tasks_path.read_text(encoding="utf-8")) == {}
    assert list(tmp_path.glob("corrupt.json.corrupt-*"))


def test_json_persistence_preserves_pending_approval(tmp_path):
    state = base_state("approval-task")
    state["status"] = "waiting_approval"
    state["execution_step"] = "approval"
    state["pending_approval"] = {
        "request_id": "approval-task-approval",
        "task_id": "approval-task",
        "action": "send_email",
        "arguments": {"recipient": "test@example.com"},
        "status": "pending",
    }
    store = TaskDatabase(tasks_path=tmp_path / "tasks.json", checkpoints_path=tmp_path / "checkpoints")
    store.save_task(state)
    loaded = TaskDatabase(tasks_path=tmp_path / "tasks.json", checkpoints_path=tmp_path / "checkpoints").load_task("approval-task")
    assert loaded["status"] == "waiting_approval"
    assert loaded["pending_approval"]["action"] == "send_email"


def test_existing_sqlite_task_is_migrated_and_backed_up(tmp_path):
    legacy = tmp_path / "tasks.db"
    connection = sqlite3.connect(legacy)
    connection.execute(
        """CREATE TABLE tasks (
            task_id TEXT PRIMARY KEY,
            user_request TEXT NOT NULL,
            status TEXT NOT NULL,
            progress TEXT NOT NULL,
            selected_tools TEXT NOT NULL,
            tool_results TEXT NOT NULL,
            retry_counts TEXT NOT NULL,
            pending_approval TEXT,
            approval_decision TEXT,
            final_response TEXT
        )"""
    )
    connection.execute(
        "INSERT INTO tasks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            "migrated-task",
            "search Python",
            "completed",
            json.dumps(["Task created"]),
            json.dumps(["search_tool"]),
            json.dumps([{"name": "search_tool", "success": True, "result": []}]),
            json.dumps({"search_tool": 1}),
            None,
            None,
            "search_tool: []",
        ),
    )
    connection.commit()
    connection.close()

    store = TaskDatabase(database_path=legacy, checkpoints_path=tmp_path / "checkpoints")
    loaded = store.load_task("migrated-task")
    assert loaded is not None
    assert loaded["original_request"] == "search Python"
    assert loaded["status"] == "completed"
    assert list(tmp_path.glob("tasks.db.backup-*"))
    assert (tmp_path / "tasks.db.migration-complete").exists()
