import os
from typing import Any

from app.config import GEMINI_MODEL


class GeminiPlanningError(RuntimeError):
    """Raised when a configured Gemini request cannot be completed."""


class DeterministicPlanner:
    """Local fallback planner used when no Gemini API key is configured."""

    def plan(self, request: str) -> list[dict[str, Any]]:
        import re

        text = request.lower()
        calls: list[dict[str, Any]] = []
        if "send email" in text or "email" in text:
            return [{
                "name": "send_email",
                "arguments": {
                    "recipient": "user@example.com",
                    "subject": "Approved action",
                    "body": "Test message",
                },
            }]
        if "delete file" in text or "delete " in text:
            paths = re.findall(r"[\w.-]+\.[\w]+", request)
            return [{"name": "delete_file", "arguments": {"path": paths[0] if paths else "demo.txt"}}]

        number_pattern = r"-?\d+(?:\.\d+)?"
        operation_words = {
            "subtract": ("subtract", "minus"),
            "multiply": ("multiply", "times"),
            "divide": ("divide",),
        }
        operation = "add"
        for candidate, words in operation_words.items():
            if any(word in text for word in words):
                operation = candidate
                break
        numbers = re.findall(number_pattern, text)
        if len(numbers) >= 2 and any(
            word in text for word in ("add", "plus", "+", "subtract", "minus", "multiply", "times", "divide")
        ):
            calls.append({
                "name": "calculator_tool",
                "arguments": {"a": float(numbers[0]), "b": float(numbers[1]), "operation": operation},
            })

        if "search " in text or "find " in text or "knowledge" in text:
            query = re.sub(r"\b(search|find|for|knowledge base)\b", "", request, flags=re.IGNORECASE).strip(" .")
            calls.append({"name": "search_tool", "arguments": {"query": query or "Python"}})
        if "report" in text:
            calls.append({"name": "report_tool", "arguments": {"title": "Task Report", "content": request}})
        return calls


class LLMClient:
    """Gemini tool-call client with deterministic no-key behavior for local use."""

    provider = "Google Gemini"

    def __init__(self, mock_responses: list[Any] | None = None):
        self.mock_responses = iter(mock_responses or [])
        self.model = GEMINI_MODEL
        self.last_planning_mode = "mock" if mock_responses is not None else "not_started"
        self.live_call_succeeded = False

    def plan(self, request: str) -> list[dict[str, Any]]:
        if self.last_planning_mode == "mock":
            try:
                response = next(self.mock_responses)
                return self._normalize_mock_response(response)
            except StopIteration:
                return []

        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not api_key:
            self.last_planning_mode = "deterministic_fallback"
            return DeterministicPlanner().plan(request)

        self.last_planning_mode = "gemini"
        try:
            from langchain_core.messages import HumanMessage, SystemMessage
            from langchain_google_genai import ChatGoogleGenerativeAI
            from app.agent.prompts import SYSTEM_PROMPT
            from app.tools.registered_tools import tools

            model = ChatGoogleGenerativeAI(
                model=self.model,
                api_key=api_key,
            )
            response = model.bind_tools(tools).invoke([
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=request),
            ])
        except Exception as exc:
            self.live_call_succeeded = False
            safe_message = str(exc) or exc.__class__.__name__
            safe_message = safe_message.replace(api_key, "[REDACTED]")
            raise GeminiPlanningError(
                f"Gemini planning request failed ({exc.__class__.__name__}): {safe_message}"
            ) from exc

        self.live_call_succeeded = True
        return [
            {"name": call["name"], "arguments": call.get("args", {})}
            for call in getattr(response, "tool_calls", [])
        ]

    def _normalize_mock_response(self, response: Any) -> list[dict[str, Any]]:
        if isinstance(response, list):
            return response
        if isinstance(response, dict) and "name" in response:
            return [response]
        raise ValueError("Mock planner response must be a tool call or list of tool calls")
