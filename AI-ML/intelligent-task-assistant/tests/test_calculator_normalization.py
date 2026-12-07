import pytest
from pydantic import ValidationError

from app.agent.nodes import execute_tool
from app.schemas.models import CalculatorArguments
from app.tools.registered_tools import calculator_tool


@pytest.mark.parametrize(
    ("operation", "normalized", "expected"),
    [
        ("addition", "add", 300.0),
        ("plus", "add", 300.0),
        ("sum", "add", 300.0),
        ("subtraction", "subtract", -50.0),
        ("minus", "subtract", -50.0),
        ("multiplication", "multiply", 21875.0),
        ("times", "multiply", 21875.0),
        ("product", "multiply", 21875.0),
        ("division", "divide", 125.0 / 175.0),
        ("divided_by", "divide", 125.0 / 175.0),
    ],
)
def test_calculator_operation_aliases_normalize_and_execute(operation, normalized, expected):
    arguments = {"a": 125, "b": 175, "operation": operation}

    validated = CalculatorArguments.model_validate(arguments)

    assert validated.operation == normalized
    assert execute_tool("calculator_tool", arguments) == pytest.approx(expected)


def test_unsupported_calculator_operation_remains_invalid():
    with pytest.raises(ValidationError):
        CalculatorArguments.model_validate({"a": 125, "b": 175, "operation": "power"})


def test_registered_calculator_tool_accepts_normalized_alias():
    assert calculator_tool.invoke({"a": 125, "b": 175, "operation": "addition"}) == 300.0


def test_agent_executes_gemini_calculator_alias(temp_agent):
    executed_arguments = []

    def execute_and_record(name, arguments):
        executed_arguments.append(arguments)
        return execute_tool(name, arguments)

    agent = temp_agent([[
        {
            "name": "calculator_tool",
            "arguments": {"a": 125, "b": 175, "operation": "addition"},
        }
    ]], executor=execute_and_record)

    result = agent.run("add 125 and 175")

    assert result["status"] == "completed"
    assert result["tool_results"][0]["result"] == 300.0
    assert executed_arguments[0]["operation"] == "add"
