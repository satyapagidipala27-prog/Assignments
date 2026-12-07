from typing import Any


APPROVAL_REQUIRED = {"send_email", "delete_file"}


def create_pending_approval(task_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    return {
        "request_id": f"{task_id}-approval",
        "task_id": task_id,
        "action": action,
        "arguments": arguments,
        "status": "pending",
    }
