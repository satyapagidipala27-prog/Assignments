import pytest

from app.agent.graph import IntelligentTaskAgent
from app.agent.llm_client import LLMClient


@pytest.fixture(autouse=True)
def prevent_live_gemini_calls(monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)


@pytest.fixture
def temp_agent(tmp_path):
    def create(responses=None, executor=None, max_retries=3):
        llm = LLMClient(responses)
        return IntelligentTaskAgent(
            database_path=tmp_path / "tasks.db",
            max_retries=max_retries,
            llm=llm,
            tool_executor=executor,
        )
    return create
