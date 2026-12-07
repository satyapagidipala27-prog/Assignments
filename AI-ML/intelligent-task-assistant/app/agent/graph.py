import uuid
from datetime import datetime, timezone
from typing import Any, Callable

from langgraph.graph import END, StateGraph
from pydantic import ValidationError

from app.agent.llm_client import LLMClient
from app.agent.nodes import RetryableToolError, execute_tool
from app.config import MAX_RETRIES
from app.persistence.database import JsonTaskStore
from app.safety.approval import create_pending_approval
from app.safety.guardrails import is_sensitive_action, validate_action
from app.schemas.models import (
    ApprovalDecision,
    ApprovalRequest,
    AgentState,
    CalculatorArguments,
    DeleteFileArguments,
    ReportArguments,
    SearchArguments,
    SendEmailArguments,
    TaskState,
    ToolCall,
    ToolExecutionResult,
    UserTaskRequest,
)
from app.utils.logger import get_logger, redact_secrets


ARGUMENT_MODELS = {
    "calculator_tool": CalculatorArguments,
    "search_tool": SearchArguments,
    "report_tool": ReportArguments,
    "send_email": SendEmailArguments,
    "delete_file": DeleteFileArguments,
}


class IntelligentTaskAgent:
    """Run tasks through a compiled LangGraph and persist state as JSON."""

    def __init__(
        self,
        database_path: str | None = None,
        tasks_path: str | None = None,
        checkpoints_path: str | None = None,
        max_retries: int | None = None,
        llm: LLMClient | None = None,
        tool_executor: Callable[[str, dict[str, Any]], Any] | None = None,
    ):
        self.database = JsonTaskStore(
            database_path=database_path,
            tasks_path=tasks_path,
            checkpoints_path=checkpoints_path,
        )
        self.max_retries = max_retries if max_retries is not None else MAX_RETRIES
        if self.max_retries < 1:
            raise ValueError("max_retries must be at least 1")
        self.llm = llm or LLMClient()
        self.tool_executor = tool_executor or execute_tool
        self.logger = get_logger()
        self.compiled_graph = self._build_graph()

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _validated_state(self, state: dict[str, Any]) -> dict[str, Any]:
        return TaskState.model_validate(state).model_dump(mode="json")

    def _save(self, state: dict[str, Any], updates: dict[str, Any] | None = None) -> dict[str, Any]:
        merged = {**state, **(updates or {})}
        now = self._now()
        merged.setdefault("created_at", now)
        merged["updated_at"] = now
        timestamps = dict(merged.get("timestamps") or {})
        timestamps.setdefault("created", merged["created_at"])
        timestamps["updated"] = now
        merged["timestamps"] = timestamps
        validated = self._validated_state(merged)
        self.database.save_task(validated)
        return validated

    def _build_graph(self):
        graph = StateGraph(AgentState)
        graph.add_node("dispatch", self.dispatch_node)
        graph.add_node("planning", self.planning_node)
        graph.add_node("validation", self.validation_node)
        graph.add_node("tool_execution", self.tool_execution_node)
        graph.add_node("retry", self.retry_node)
        graph.add_node("approval", self.approval_node)
        graph.add_node("completion", self.completion_node)
        graph.set_entry_point("dispatch")
        graph.add_conditional_edges(
            "dispatch",
            self.route_from_saved_state,
            {
                "planning": "planning",
                "validation": "validation",
                "tool_execution": "tool_execution",
                "approval": "approval",
                "completion": "completion",
            },
        )
        graph.add_edge("planning", "validation")
        graph.add_conditional_edges(
            "validation",
            self.route_after_validation,
            {
                "tool_execution": "tool_execution",
                "approval": "approval",
                "completion": "completion",
            },
        )
        graph.add_conditional_edges(
            "tool_execution",
            self.route_after_tool,
            {
                "retry": "retry",
                "validation": "validation",
                "completion": "completion",
            },
        )
        graph.add_edge("retry", "tool_execution")
        graph.add_conditional_edges(
            "approval",
            self.route_after_approval,
            {
                "validation": "validation",
                "completion": "completion",
            },
        )
        graph.add_edge("completion", END)
        return graph.compile()

    def _base_state(self, request: str, task_id: str) -> dict[str, Any]:
        now = self._now()
        state = {
            "task_id": task_id,
            "user_request": request,
            "original_request": request,
            "status": "running",
            "execution_step": "planning",
            "planned_calls": [],
            "current_tool_index": 0,
            "current_call": None,
            "progress": ["Task created"],
            "selected_tools": [],
            "tool_results": [],
            "retry_counts": {},
            "retryable": False,
            "last_error": None,
            "error_kind": None,
            "pending_approval": None,
            "approval_decision": None,
            "approved_action_id": None,
            "approved_action_executed": False,
            "final_response": None,
            "created_at": now,
            "updated_at": now,
            "paused_at": None,
            "completed_at": None,
            "timestamps": {"created": now, "updated": now},
        }
        return self._validated_state(state)

    def _persist_update(self, state: AgentState, updates: dict[str, Any]) -> dict[str, Any]:
        return self._save(dict(state), updates)

    def dispatch_node(self, state: AgentState) -> dict[str, Any]:
        return dict(state)

    def route_from_saved_state(self, state: AgentState) -> str:
        step = state.get("execution_step", "planning")
        if step in {"planning", "validation", "tool_execution", "approval", "completion"}:
            return step
        return "completion"

    def planning_node(self, state: AgentState) -> dict[str, Any]:
        self.logger.info("Task %s planning started", state["task_id"])
        try:
            calls = self.llm.plan(state["user_request"])
            validated_calls = [ToolCall.model_validate(call).model_dump(mode="json") for call in calls]
        except Exception as exc:
            message = f"Planning failed: {str(exc) or exc.__class__.__name__}"
            self.logger.error(
                "Task %s planning failed with %s",
                state["task_id"],
                exc.__class__.__name__,
            )
            return self._persist_update(state, {
                "status": "failed",
                "last_error": message,
                "error_kind": "planning_error",
                "execution_step": "completion",
                "progress": [*state.get("progress", []), message],
            })
        selected = [call["name"] for call in validated_calls]
        progress = [*state.get("progress", []), "Agent planned tool calls"]
        self.logger.info(
            "Task %s planned tools=%s model=%s mode=%s",
            state["task_id"],
            selected,
            self.llm.model,
            self.llm.last_planning_mode,
        )
        return self._persist_update(state, {
            "planned_calls": validated_calls,
            "selected_tools": selected,
            "execution_step": "validation",
            "progress": progress,
        })

    def validation_node(self, state: AgentState) -> dict[str, Any]:
        calls = state.get("planned_calls", [])
        index = state.get("current_tool_index", 0)
        if index >= len(calls):
            return self._persist_update(state, {
                "execution_step": "completion",
                "current_call": None,
            })
        try:
            call = ToolCall.model_validate(calls[index])
            if not validate_action(call.name):
                raise ValueError("Unauthorized tool")
            argument_model = ARGUMENT_MODELS[call.name]
            validated_arguments = argument_model.model_validate(call.arguments)
            call = call.model_copy(
                update={"arguments": validated_arguments.model_dump(mode="json")}
            )
        except (ValidationError, ValueError, KeyError) as exc:
            message = str(exc)
            result = ToolExecutionResult(
                name=str(calls[index].get("name", "unknown")),
                success=False,
                error=message,
                attempts=0,
            ).model_dump(mode="json")
            return self._persist_update(state, {
                "status": "rejected" if "Unauthorized tool" in message else "failed",
                "last_error": message,
                "error_kind": "invalid_input",
                "tool_results": [*state.get("tool_results", []), result],
                "progress": [*state.get("progress", []), "Tool call validation failed"],
                "execution_step": "completion",
            })

        updates: dict[str, Any] = {
            "current_call": call.model_dump(mode="json"),
            "last_error": None,
            "error_kind": None,
            "execution_step": "approval" if is_sensitive_action(call.name) else "tool_execution",
        }
        if is_sensitive_action(call.name):
            pending = state.get("pending_approval")
            if not pending or pending.get("request_id") != f"{state['task_id']}-approval-{index}":
                pending = create_pending_approval(state["task_id"], call.name, call.arguments)
                pending["request_id"] = f"{state['task_id']}-approval-{index}"
                updates["approved_action_id"] = None
                updates["approved_action_executed"] = False
                updates["approval_decision"] = None
            updates["pending_approval"] = ApprovalRequest.model_validate(pending).model_dump(mode="json")
            updates["status"] = "waiting_approval"
            updates["paused_at"] = self._now()
            updates["progress"] = [*state.get("progress", []), f"Approval requested for {call.name}"]
            self.logger.info("Task %s approval requested for %s", state["task_id"], call.name)
        return self._persist_update(state, updates)

    def route_after_validation(self, state: AgentState) -> str:
        step = state.get("execution_step")
        if step == "approval":
            return "approval"
        if step == "tool_execution":
            return "tool_execution"
        return "completion"

    def _retry_key(self, state: AgentState, call: dict[str, Any]) -> str:
        name = call["name"]
        same_name_count = sum(1 for item in state.get("planned_calls", []) if item.get("name") == name)
        return name if same_name_count == 1 else f"{state.get('current_tool_index', 0)}:{name}"

    def tool_execution_node(self, state: AgentState) -> dict[str, Any]:
        call = state.get("current_call")
        if not call:
            return self._persist_update(state, {
                "status": "failed",
                "last_error": "No validated tool call is available.",
                "error_kind": "invalid_state",
                "execution_step": "completion",
            })

        name = call["name"]
        key = self._retry_key(state, call)
        attempt = state.get("retry_counts", {}).get(key, 0) + 1
        self.logger.info("Task %s tool %s start attempt=%s", state["task_id"], name, attempt)
        try:
            result = self.tool_executor(name, call["arguments"])
            if result is None:
                raise ValueError("Tool returned no result.")
            typed_result = ToolExecutionResult(
                name=name,
                success=True,
                result=result,
                attempts=attempt,
            ).model_dump(mode="json")
            self.logger.info("Task %s tool %s completed on attempt=%s", state["task_id"], name, attempt)
            return self._persist_update(state, {
                "tool_results": [*state.get("tool_results", []), typed_result],
                "retry_counts": {**state.get("retry_counts", {}), key: attempt},
                "retryable": False,
                "last_error": None,
                "error_kind": None,
                "current_tool_index": state.get("current_tool_index", 0) + 1,
                "execution_step": "validation",
                "progress": [*state.get("progress", []), f"{name} completed"],
            })
        except Exception as exc:
            retryable = isinstance(exc, (RetryableToolError, TimeoutError, ConnectionError))
            # Keep compatibility with existing deterministic tests while classifying by type first.
            if isinstance(exc, RuntimeError) and "transient" in str(exc).lower():
                retryable = True
            message = redact_secrets(str(exc) or exc.__class__.__name__)
            typed_result = ToolExecutionResult(
                name=name,
                success=False,
                error=message,
                attempts=attempt,
            ).model_dump(mode="json")
            exhausted = attempt >= self.max_retries
            should_retry = retryable and not exhausted
            update = {
                "tool_results": [*state.get("tool_results", []), typed_result],
                "retry_counts": {**state.get("retry_counts", {}), key: attempt},
                "retryable": should_retry,
                "last_error": message,
                "error_kind": "retryable" if retryable else "permanent",
                "progress": [*state.get("progress", []), f"{name} failed on attempt {attempt}: {message}"],
            }
            if should_retry:
                update["execution_step"] = "tool_execution"
            else:
                update["status"] = "failed"
                update["execution_step"] = "completion"
                if retryable and exhausted:
                    update["last_error"] = f"{name} failed after {self.max_retries} attempts: {message}"
            self.logger.error(
                "Task %s tool %s failed attempt=%s retryable=%s error=%s",
                state["task_id"], name, attempt, retryable, message,
            )
            return self._persist_update(state, update)

    def route_after_tool(self, state: AgentState) -> str:
        if state.get("retryable"):
            return "retry"
        if state.get("status") == "failed":
            return "completion"
        if state.get("execution_step") == "validation":
            return "validation"
        return "completion"

    def retry_node(self, state: AgentState) -> dict[str, Any]:
        call = state.get("current_call") or {}
        self.logger.warning("Task %s retrying tool %s", state["task_id"], call.get("name", "unknown"))
        return self._persist_update(state, {
            "retryable": False,
            "execution_step": "tool_execution",
            "progress": [*state.get("progress", []), "Retrying transient tool failure"],
        })

    def approval_node(self, state: AgentState) -> dict[str, Any]:
        pending_data = state.get("pending_approval")
        if not pending_data:
            return self._persist_update(state, {
                "status": "failed",
                "last_error": "Approval node reached without a pending request.",
                "error_kind": "invalid_state",
                "execution_step": "completion",
            })
        pending = ApprovalRequest.model_validate(pending_data)
        decision_data = state.get("approval_decision")
        if not decision_data:
            return self._persist_update(state, {
                "status": "waiting_approval",
                "execution_step": "completion",
                "paused_at": state.get("paused_at") or self._now(),
                "final_response": f"Task paused. Approval required for {pending.action}.",
            })

        decision = ApprovalDecision.model_validate(decision_data)
        if decision.task_id != pending.task_id or decision.action != pending.action or decision.request_id != pending.request_id:
            return self._persist_update(state, {
                "status": "rejected",
                "last_error": "Approval decision does not match the pending task and action.",
                "error_kind": "approval_mismatch",
                "execution_step": "completion",
            })
        if not decision.approved:
            return self._persist_update(state, {
                "status": "rejected",
                "pending_approval": None,
                "approval_decision": decision.model_dump(mode="json"),
                "execution_step": "completion",
                "final_response": "Sensitive action rejected; no action was executed.",
                "progress": [*state.get("progress", []), "Approval rejected"],
            })

        if state.get("approved_action_executed"):
            return self._persist_update(state, {
                "status": "failed",
                "pending_approval": None,
                "last_error": "Approved action was already marked as executed; refusing duplicate execution.",
                "error_kind": "duplicate_prevented",
                "execution_step": "completion",
            })

        arguments = ARGUMENT_MODELS[pending.action].model_validate(pending.arguments).model_dump()
        approved_id = pending.request_id
        state_before_execution = self._persist_update(state, {
            "approved_action_id": approved_id,
            "approved_action_executed": True,
            "pending_approval": {**pending.model_dump(mode="json"), "status": "executing"},
            "progress": [*state.get("progress", []), f"Approved {pending.action}; executing mock action"],
        })
        try:
            result = self.tool_executor(pending.action, arguments)
            if result is None:
                raise ValueError("Approved action returned no result.")
        except Exception as exc:
            return self._persist_update(state_before_execution, {
                "status": "failed",
                "pending_approval": None,
                "last_error": f"Approved action failed: {exc}",
                "error_kind": "approved_action_failure",
                "execution_step": "completion",
                "approval_decision": decision.model_dump(mode="json"),
            })

        result_record = ToolExecutionResult(
            name=pending.action,
            success=True,
            result=result,
            attempts=1,
        ).model_dump(mode="json")
        self.logger.info("Task %s approval granted and action executed: %s", state["task_id"], pending.action)
        next_index = state.get("current_tool_index", 0) + 1
        return self._persist_update(state_before_execution, {
            "status": "running",
            "pending_approval": None,
            "approval_decision": decision.model_dump(mode="json"),
            "current_tool_index": next_index,
            "execution_step": "validation",
            "tool_results": [*state.get("tool_results", []), result_record],
            "final_response": None,
            "progress": [*state.get("progress", []), f"{pending.action} completed after approval"],
        })

    def route_after_approval(self, state: AgentState) -> str:
        if state.get("execution_step") == "validation" and state.get("status") == "running":
            return "validation"
        return "completion"

    def completion_node(self, state: AgentState) -> dict[str, Any]:
        status = state.get("status", "running")
        if status == "waiting_approval":
            response = state.get("final_response") or "Task paused. Human approval is required."
        elif status == "rejected":
            response = state.get("final_response") or "Task rejected."
        elif status == "failed":
            response = state.get("last_error") or "Task failed."
        else:
            successful = [item for item in state.get("tool_results", []) if item.get("success")]
            if successful:
                response = "\n".join(f"{item['name']}: {item['result']}" for item in successful)
            else:
                response = "Request understood, but no matching tool call was needed."
            status = "completed"
        updates: dict[str, Any] = {
            "status": status,
            "execution_step": "completion",
            "final_response": response,
            "progress": [*state.get("progress", []), "Final response produced"],
        }
        if status in {"completed", "failed", "rejected"}:
            updates["completed_at"] = self._now()
        saved = self._persist_update(state, updates)
        self.logger.info("Task %s completed with status=%s", state["task_id"], status)
        return saved

    def _invoke(self, state: dict[str, Any]) -> dict[str, Any]:
        validated = self._validated_state(state)
        result = self.compiled_graph.invoke(validated)
        return self._validated_state(result)

    def run(self, request: str, task_id: str | None = None) -> dict[str, Any]:
        validated = UserTaskRequest(request=request, task_id=task_id)
        identifier = validated.task_id or str(uuid.uuid4())
        state = self._base_state(validated.request, identifier)
        self.logger.info("Task %s created", identifier)
        self.database.save_task(state)
        return self._invoke(state)

    def resume(self, task_id: str) -> dict[str, Any] | None:
        state = self.database.load_task(task_id)
        if not state:
            return None
        state = self._validated_state(state)
        self.logger.info("Task %s resume requested at step=%s", task_id, state.get("execution_step"))
        if state["status"] == "waiting_approval":
            return state
        if state["status"] in {"completed", "failed", "rejected"}:
            return state
        return self._invoke(state)

    def approve(self, task_id: str, approved: bool, reason: str | None = None) -> dict[str, Any]:
        state = self.database.load_task(task_id)
        if not state:
            raise ValueError("Unknown task ID")
        state = self._validated_state(state)
        pending_data = state.get("pending_approval")
        if not pending_data or state["status"] != "waiting_approval":
            raise ValueError("No pending approval")
        pending = ApprovalRequest.model_validate(pending_data)
        decision = ApprovalDecision(
            task_id=task_id,
            action=pending.action,
            request_id=pending.request_id,
            approved=approved,
            reason=reason,
        )
        self.logger.info("Task %s approval decision=%s action=%s", task_id, approved, pending.action)
        state.update({
            "approval_decision": decision.model_dump(mode="json"),
            "status": "running",
            "execution_step": "approval",
            "final_response": None,
        })
        self.database.save_task(self._validated_state(state))
        return self._invoke(state)

    def list_tasks(self) -> list[dict[str, Any]]:
        return self.database.list_tasks()

    def configured_model(self) -> dict[str, Any]:
        return {
            "provider": self.llm.provider,
            "model": self.llm.model,
            "planning_mode": self.llm.last_planning_mode,
            "live_call_succeeded": self.llm.live_call_succeeded,
        }
