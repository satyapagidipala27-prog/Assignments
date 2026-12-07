
from langchain_core.tools import tool

from app.schemas.models import CalculatorArguments
from app.tools.search_tool import search_information
from app.tools.calculator_tool import calculate
from app.tools.report_tool import generate_report
from app.config import REPORTS_PATH


@tool
def search_tool(query: str) -> list:
    """Search the knowledge base for information about a topic."""
    return search_information(query)


@tool(args_schema=CalculatorArguments)
def calculator_tool(
    a: float,
    b: float,
    operation: str
) -> float:
    """Perform addition, subtraction, multiplication or division."""
    return calculate(a, b, operation)


@tool
def report_tool(title: str, content: str) -> str:
    """Generate a formatted report using the provided title and content."""
    return generate_report(title, content, output_dir=REPORTS_PATH)


@tool
def send_email(recipient: str, subject: str, body: str) -> dict:
    """Request a mocked email send. This action always requires human approval."""
    return {"sent": True, "mock": True, "recipient": recipient}


@tool
def delete_file(path: str) -> dict:
    """Request a mocked file deletion. This action always requires human approval."""
    return {"deleted": True, "mock": True, "path": path}


# Register all available tools
tools = [
    search_tool,
    calculator_tool,
    report_tool,
    send_email,
    delete_file,
]
