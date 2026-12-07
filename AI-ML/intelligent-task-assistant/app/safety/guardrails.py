def is_sensitive_action(action: str) -> bool:
    return action in {"send_email", "delete_file"}


def validate_action(action: str) -> bool:
    return action in {"calculator_tool", "search_tool", "report_tool", "send_email", "delete_file"}


def tool_output_is_untrusted() -> bool:
    return True
