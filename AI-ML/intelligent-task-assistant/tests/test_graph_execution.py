from app.agent.graph import IntelligentTaskAgent
from app.agent.llm_client import LLMClient


def test_run_invokes_compiled_langgraph(tmp_path, monkeypatch):
    agent = IntelligentTaskAgent(
        tasks_path=tmp_path / "tasks.json",
        llm=LLMClient([[{"name": "calculator_tool", "arguments": {"a": 4, "b": 5, "operation": "add"}}]]),
    )
    original_invoke = agent.compiled_graph.invoke
    calls = []

    def invoke_spy(*args, **kwargs):
        calls.append(True)
        return original_invoke(*args, **kwargs)

    monkeypatch.setattr(agent.compiled_graph, "invoke", invoke_spy)
    result = agent.run("add 4 and 5")
    assert calls == [True]
    assert result["tool_results"][0]["result"] == 9.0


def test_compiled_graph_has_conditional_routing(tmp_path):
    agent = IntelligentTaskAgent(tasks_path=tmp_path / "tasks.json", llm=LLMClient([]))
    nodes = set(agent.compiled_graph.get_graph().nodes)
    edges = agent.compiled_graph.get_graph().edges
    assert {"planning", "validation", "tool_execution", "retry", "approval", "completion"} <= nodes
    assert any(edge.conditional for edge in edges)
