from enum import Enum
from typing import Any, Literal, TypedDict

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator, model_validator


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"
    REJECTED = "rejected"


class UserTaskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request: str = Field(min_length=1)
    task_id: str | None = None


class CalculatorArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    a: float
    b: float
    operation: Literal[
        "add",
        "subtract",
        "multiply",
        "divide",
        "addition",
        "plus",
        "sum",
        "subtraction",
        "minus",
        "multiplication",
        "times",
        "product",
        "division",
        "divided_by",
    ]

    @field_validator("operation", mode="before")
    @classmethod
    def normalize_operation(cls, value: Any) -> Any:
        aliases = {
            "addition": "add",
            "plus": "add",
            "sum": "add",
            "subtraction": "subtract",
            "minus": "subtract",
            "multiplication": "multiply",
            "times": "multiply",
            "product": "multiply",
            "division": "divide",
            "divided_by": "divide",
        }
        return aliases.get(value, value) if isinstance(value, str) else value


class SearchArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(min_length=1)


class ReportArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)


class SendEmailArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    recipient: str = Field(min_length=3)
    subject: str = Field(default="Approved action", min_length=1)
    body: str = Field(default="Test message", min_length=1)


class DeleteFileArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: str = Field(min_length=1)


class ToolCall(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1)
    arguments: dict[str, Any]


class ToolExecutionResult(BaseModel):
    name: str
    success: bool
    result: Any = None
    error: str | None = None
    attempts: int = Field(default=1, ge=0)


class KnowledgeSearchResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str
    content: str


class ApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: str
    task_id: str
    action: Literal["send_email", "delete_file"]
    arguments: dict[str, Any]
    status: Literal["pending", "approved", "rejected", "executing", "executed"] = "pending"


class ApprovalDecision(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_id: str
    action: Literal["send_email", "delete_file"]
    request_id: str
    approved: StrictBool
    reason: str | None = None


class TaskState(BaseModel):
    model_config = ConfigDict(extra="forbid")
    task_id: str
    user_request: str
    original_request: str | None = None
    status: TaskStatus = TaskStatus.PENDING
    execution_step: str = "planning"
    planned_calls: list[ToolCall] = Field(default_factory=list)
    current_tool_index: int = Field(default=0, ge=0)
    current_call: ToolCall | None = None
    selected_tools: list[str] = Field(default_factory=list)
    tool_results: list[ToolExecutionResult] = Field(default_factory=list)
    retry_counts: dict[str, int] = Field(default_factory=dict)
    retryable: bool = False
    last_error: str | None = None
    error_kind: str | None = None
    pending_approval: ApprovalRequest | None = None
    approval_decision: ApprovalDecision | None = None
    approved_action_id: str | None = None
    approved_action_executed: bool = False
    progress: list[str] = Field(default_factory=list)
    final_response: str | None = None
    created_at: str | None = None
    updated_at: str | None = None
    paused_at: str | None = None
    completed_at: str | None = None
    timestamps: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="after")
    def set_original_request(self):
        if self.original_request is None:
            self.original_request = self.user_request
        return self


class AgentState(TypedDict, total=False):
    task_id: str
    user_request: str
    original_request: str
    status: str
    execution_step: str
    planned_calls: list[dict[str, Any]]
    current_tool_index: int
    current_call: dict[str, Any] | None
    selected_tools: list[str]
    tool_results: list[dict[str, Any]]
    retry_counts: dict[str, int]
    retryable: bool
    last_error: str | None
    error_kind: str | None
    pending_approval: dict[str, Any] | None
    approval_decision: dict[str, Any] | None
    approved_action_id: str | None
    approved_action_executed: bool
    progress: list[str]
    final_response: str | None
    created_at: str | None
    updated_at: str | None
    paused_at: str | None
    completed_at: str | None
    timestamps: dict[str, str]
