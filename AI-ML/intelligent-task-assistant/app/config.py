from pathlib import Path
import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TASKS_JSON_PATH = Path(os.getenv("TASKS_JSON_PATH", PROJECT_ROOT / "data" / "tasks.json"))
CHECKPOINTS_PATH = Path(os.getenv("CHECKPOINTS_PATH", PROJECT_ROOT / "data" / "checkpoints"))
# Used only for one-time migration from an existing SQLite task store.
LEGACY_DATABASE_PATH = Path(
    os.getenv("LEGACY_DATABASE_PATH", os.getenv("DATABASE_PATH", PROJECT_ROOT / "data" / "tasks.db"))
)
LOG_PATH = Path(os.getenv("LOG_PATH", PROJECT_ROOT / "logs" / "assistant.log"))
REPORTS_PATH = Path(os.getenv("REPORTS_PATH", PROJECT_ROOT / "reports"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
