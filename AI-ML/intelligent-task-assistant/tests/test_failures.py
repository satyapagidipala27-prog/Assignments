from app.agent.llm_client import LLMClient
from app.agent.graph import IntelligentTaskAgent


def test_6_handles_tool_exception(temp_agent):
    def broken(name, arguments):
        raise RuntimeError("tool failed")
    agent = temp_agent([[{"name": "calculator_tool", "arguments": {"a": 1, "b": 2, "operation": "add"}}]], broken)
    result = agent.run("add")
    assert result["status"] == "failed"


def test_7_recovers_after_transient_failure(temp_agent):
    attempts = {"count": 0}
    def flaky(name, arguments):
        attempts["count"] += 1
        if attempts["count"] == 1:
            raise RuntimeError("transient network error")
        return 10
    agent = temp_agent([[{"name": "calculator_tool", "arguments": {"a": 1, "b": 9, "operation": "add"}}]], flaky)
    result = agent.run("add")
    assert result["status"] == "completed"
    assert result["tool_results"][0]["attempts"] == 1 or result["tool_results"][-1]["success"]


def test_8_stops_at_retry_limit(temp_agent):
    def always_transient(name, arguments):
        raise RuntimeError("transient failure")
    agent = temp_agent([[{"name": "search_tool", "arguments": {"query": "Python"}}]], always_transient, max_retries=3)
    result = agent.run("search Python")
    assert result["status"] == "failed"
    assert agent.database.load_task(result["task_id"])["retry_counts"]["search_tool"] == 3


def test_9_rejects_invalid_arguments(temp_agent):
    agent = temp_agent([[{"name": "calculator_tool", "arguments": {"a": 1, "b": 0, "operation": "divide"}}]])
    result = agent.run("divide")
    assert result["status"] == "failed"
    assert "Division by zero" in result["final_response"]


def test_10_handles_missing_result(temp_agent):
    def missing(name, arguments):
        return None
    agent = temp_agent([[{"name": "search_tool", "arguments": {"query": "Python"}}]], missing)
    result = agent.run("search")
    assert result["status"] == "failed"
    assert "no result" in result["final_response"].lower()
