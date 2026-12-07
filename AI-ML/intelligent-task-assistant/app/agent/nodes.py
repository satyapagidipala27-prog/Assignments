from typing import Any

from app.schemas.models import (
    CalculatorArguments,
    DeleteFileArguments,
    KnowledgeSearchResult,
    ReportArguments,
    SearchArguments,
    SendEmailArguments,
)
from app.tools.calculator_tool import calculate
from app.tools.search_tool import search_information
from app.tools.report_tool import generate_report


class RetryableToolError(RuntimeError):
    """Raised for temporary tool errors that may succeed on a later attempt."""


def execute_tool(name: str, arguments: dict[str, Any]) -> Any:
    if name == "calculator_tool":
        validated = CalculatorArguments.model_validate(arguments)
        result = calculate(**validated.model_dump())
        if isinstance(result, bool) or not isinstance(result, (int, float)):
            raise TypeError("Calculator returned a non-numeric result.")
        return float(result)
    if name == "search_tool":
        validated = SearchArguments.model_validate(arguments)
        results = search_information(**validated.model_dump())
        if not isinstance(results, list):
            raise TypeError("Search tool returned an invalid result list.")
        return [KnowledgeSearchResult.model_validate(item).model_dump() for item in results]
    if name == "report_tool":
        validated = ReportArguments.model_validate(arguments)
        report = generate_report(**validated.model_dump())
        if not isinstance(report, str) or not report.strip():
            raise TypeError("Report tool returned an invalid report.")
        return report
    if name == "send_email":
        validated = SendEmailArguments.model_validate(arguments)
        return {"sent": True, "mock": True, "recipient": validated.recipient}
    if name == "delete_file":
        validated = DeleteFileArguments.model_validate(arguments)
        return {"deleted": True, "mock": True, "path": validated.path}
    raise ValueError("Unauthorized tool")
