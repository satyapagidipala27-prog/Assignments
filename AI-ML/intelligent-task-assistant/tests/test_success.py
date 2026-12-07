from app.agent.graph import IntelligentTaskAgent
from app.agent.llm_client import LLMClient


def test_1_agent_selects_calculator(temp_agent):
    agent = temp_agent([[{"name": "calculator_tool", "arguments": {"a": 100, "b": 200, "operation": "add"}}]])
    result = agent.run("add 100 and 200")
    assert "calculator_tool" in result["selected_tools"]
    assert result["status"] == "completed"


def test_2_agent_executes_tool(temp_agent):
    agent = temp_agent([[{"name": "calculator_tool", "arguments": {"a": 12, "b": 8, "operation": "multiply"}}]])
    result = agent.run("multiply")
    assert result["tool_results"][0]["success"] is True
    assert result["tool_results"][0]["result"] == 96.0


def test_3_agent_executes_multiple_tools(temp_agent):
    calls = [[
        {"name": "search_tool", "arguments": {"query": "Python"}},
        {"name": "calculator_tool", "arguments": {"a": 2, "b": 3, "operation": "add"}},
    ]]
    agent = temp_agent(calls)
    result = agent.run("search Python and add 2 and 3")
    assert len(result["tool_results"]) == 2
    assert all(item["success"] for item in result["tool_results"])


def test_4_agent_saves_persistent_state(tmp_path):
    agent = IntelligentTaskAgent(database_path=tmp_path / "state.db")
    result = agent.run("add 10 and 20")
    saved = agent.database.load_task(result["task_id"])
    assert saved is not None
    assert saved["final_response"] is not None


def test_5_agent_resumes_after_restart(tmp_path):
    first = IntelligentTaskAgent(database_path=tmp_path / "restart.db")
    created = first.run("search Python")
    restarted = IntelligentTaskAgent(database_path=tmp_path / "restart.db")
    resumed = restarted.resume(created["task_id"])
    assert resumed is not None
    assert resumed["task_id"] == created["task_id"]
