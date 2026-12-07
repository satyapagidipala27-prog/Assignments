import sys
import types

import pytest

from app.agent.llm_client import GeminiPlanningError, LLMClient


class FakeModel:
    def __init__(self, *, model, api_key):
        self.model = model
        self.api_key = api_key
        self.bound_tools = None

    def bind_tools(self, tools):
        self.bound_tools = tools
        return self

    def invoke(self, messages):
        self.messages = messages
        return types.SimpleNamespace(
            tool_calls=[{"name": "calculator_tool", "args": {"a": 100, "b": 200, "operation": "add"}}]
        )


def install_gemini_provider(monkeypatch, provider_class):
    module = types.ModuleType("langchain_google_genai")
    module.ChatGoogleGenerativeAI = provider_class
    monkeypatch.setitem(sys.modules, "langchain_google_genai", module)
    tools_module = types.ModuleType("app.tools.registered_tools")
    tools_module.tools = ["registered-tool"]
    monkeypatch.setitem(sys.modules, "app.tools.registered_tools", tools_module)


def test_missing_key_uses_deterministic_planner(monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    client = LLMClient()

    calls = client.plan("add 100 and 200")

    assert calls == [{
        "name": "calculator_tool",
        "arguments": {"a": 100.0, "b": 200.0, "operation": "add"},
    }]
    assert client.last_planning_mode == "deterministic_fallback"
    assert client.live_call_succeeded is False


def test_gemini_binds_registered_tools_and_returns_structured_call(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "primary-test-key")
    monkeypatch.setenv("GEMINI_API_KEY", "fallback-test-key")
    created = []

    class CapturingModel(FakeModel):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            created.append(self)

    install_gemini_provider(monkeypatch, CapturingModel)
    client = LLMClient()

    calls = client.plan("add 100 and 200")

    assert created[0].model == "gemini-3.5-flash-lite"
    assert created[0].api_key == "primary-test-key"
    assert created[0].bound_tools == ["registered-tool"]
    assert calls == [{
        "name": "calculator_tool",
        "arguments": {"a": 100, "b": 200, "operation": "add"},
    }]
    assert client.last_planning_mode == "gemini"
    assert client.live_call_succeeded is True


def test_gemini_key_fallback_is_supported(monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "fallback-test-key")
    created = []

    class CapturingModel(FakeModel):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            created.append(self)

    install_gemini_provider(monkeypatch, CapturingModel)

    LLMClient().plan("add 100 and 200")

    assert created[0].api_key == "fallback-test-key"


def test_configured_gemini_failure_is_raised_without_fallback(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "secret-test-key")

    class FailingModel:
        def __init__(self, **kwargs):
            pass

        def bind_tools(self, tools):
            return self

        def invoke(self, messages):
            raise RuntimeError("request failed for secret-test-key")

    install_gemini_provider(monkeypatch, FailingModel)
    client = LLMClient()

    with pytest.raises(GeminiPlanningError) as error:
        client.plan("add 100 and 200")

    assert "secret-test-key" not in str(error.value)
    assert "[REDACTED]" in str(error.value)
    assert client.last_planning_mode == "gemini"
    assert client.live_call_succeeded is False
