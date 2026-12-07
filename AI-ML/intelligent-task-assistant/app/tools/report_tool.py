from datetime import datetime
from pathlib import Path

from app.config import REPORTS_PATH


def generate_report(title: str, content: str, output_dir: str | Path | None = None) -> str:
    """Create a timestamped report and save it without overwriting."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Report title cannot be empty")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Report content cannot be empty")

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report = f"""================================
          {title.strip()}
================================

Generated At: {timestamp}

{content.strip()}

================================
          END OF REPORT
================================
"""
    directory = Path(output_dir) if output_dir is not None else REPORTS_PATH
    directory.mkdir(parents=True, exist_ok=True)
    safe_title = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in title.strip())
    path = directory / f"{safe_title}_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.txt"
    path.write_text(report, encoding="utf-8")
    return report
