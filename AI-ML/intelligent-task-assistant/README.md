# Intelligent Task Assistant

A beginner-friendly agentic AI app that plans and executes tools with LangGraph, persists task state in local JSON, retries selected transient failures, and pauses sensitive mock actions for human approval.

## Architecture and execution flow

```text
Request -> Pydantic validation -> compiled LangGraph dispatch
        -> planning -> validation -> tool execution -> completion
                                |          |
                                |          +-> retry -> tool execution
                                +-> approval -> completion or next tool
```

`IntelligentTaskAgent.run()` invokes the compiled graph. Typed `AgentState` is passed between graph nodes, and meaningful transitions are persisted. Tool output is treated as untrusted observation data; it cannot change the safety policy or independently request another action.

### LangGraph nodes and routes

- **Dispatch:** starts a new task or resumes from the saved execution step.
- **Planning:** selects calls using Gemini structured tool calling, or a deterministic local planner when no API key is configured.
- **Validation:** validates tool names and arguments with Pydantic.
- **Tool execution:** executes one validated call and stores its result.
- **Retry:** routes recognized transient errors back to execution, within the attempt limit.
- **Approval:** persists a pending action and decision; approved arguments are validated again before the mock runs.
- **Completion:** determines the final task status/response and persists it.

Conditional routes choose the planning/resume position, approval or execution, retry or next tool, and completion after failure or rejection.

## Tools

| Tool | Purpose |
|---|---|
| `calculator_tool` | Addition, subtraction, multiplication, and division; common Gemini terms such as `addition`, `sum`, and `times` are normalized to the supported operations |
| `search_tool` | Keyword search in the local knowledge base |
| `report_tool` | Timestamped report saved under configured `REPORTS_PATH` |
| `send_email` | Mock action; always requires explicit approval |
| `delete_file` | Mock action; always requires explicit approval |

The three required tools are registered with LangChain. Email and deletion are mock actions: they do not send email or remove files.

## Gemini configuration

The configured provider is Google Gemini. The default model is **`gemini-3.5-flash-lite`**, configurable with `GEMINI_MODEL`. The CLI displays the provider, configured model, and whether a real API call has succeeded in this process.

The planner uses `ChatGoogleGenerativeAI.bind_tools(tools)` and reads structured tool calls returned by Gemini. It checks `GOOGLE_API_KEY` first, then `GEMINI_API_KEY`. If neither is configured, the deterministic local planner handles supported demo requests. If a key is configured but a live request fails, the task reports a planning error; it does not silently switch to deterministic planning.

### Create an API key

Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/app/apikey). Keep it private; do not commit `.env` or paste the key into logs or source files.

Copy `.env.example` to `.env` and set:

```text
GOOGLE_API_KEY=your_gemini_api_key
# GEMINI_API_KEY=your_gemini_api_key  # accepted if GOOGLE_API_KEY is unset
GEMINI_MODEL=gemini-3.5-flash-lite
```

The project loads `.env` through `python-dotenv`. Live use requires a valid key, network access, and model availability for that key. A live call is verified only after an actual request succeeds, not merely when the client initializes.

## JSON persistence and resume

Runtime persistence uses local JSON files:

```text
data/
├── tasks.json
└── checkpoints/
    └── <task-id>.json
```

`tasks.json` is keyed by task ID. Checkpoints store task/request, status, execution step, planned calls, current tool index, results, retry counts, approval request/decision, idempotency marker, progress, and timestamps. Writes use temporary files and atomic replacement where supported. Missing files are initialized; empty or malformed JSON is quarantined before creating a fresh store.

Existing SQLite task data is supported only as a one-time migration source. Migrated data is backed up; JSON is the runtime persistence mechanism. To resume after restart, start the app and use `resume <task-id>`. It restores the validated JSON state and invokes the compiled graph from the saved step rather than repeating completed tools.

### Exactly-once limitation

In the supported mock workflow, an idempotency marker is persisted before an approved action executes, preventing repeat execution after restart. A crash around a real external side effect cannot guarantee exactly-once delivery unless the external service supports idempotency; manual reconciliation may be needed.

## Approval, guardrails, and retries

`send_email` and `delete_file` always pause in `waiting_approval`. A decision is bound to the task, action, and approval request. Rejection prevents execution. The action arguments are validated again just before execution.

Retries are limited to three attempts by default (`MAX_RETRIES=3`). `RetryableToolError`, `TimeoutError`, and `ConnectionError` are retryable; invalid arguments and ordinary permanent failures stop immediately. Counts and errors are stored in JSON.

CLI commands:

```text
list
show <task-id>
resume <task-id>
approve <task-id>
reject <task-id> [reason]
quit
```

## Install and run

In PowerShell from the project directory:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Other settings in `.env` may be configured as needed:

```text
MAX_RETRIES=3
TASKS_JSON_PATH=data/tasks.json
CHECKPOINTS_PATH=data/checkpoints
REPORTS_PATH=reports
```

Start the application:

```powershell
python -m app.main
```

Example requests: `add 100 and 200`, `search Python`, `create a report about Python`, `send email`.

Direct calculator tool invocation:

```powershell
python -c "from app.tools.registered_tools import calculator_tool; print(calculator_tool.invoke({'a': 100, 'b': 200, 'operation': 'add'}))"
```

## Tests and Gemini verification

Run all tests and the independent 15-case assignment evaluation:

```powershell
python -m pytest tests -v
python -m pytest tests/evaluation/test_assignment_evaluation.py -v
```

Automated tests mock Gemini and do not make real API calls. With `.env` configured, submit a request that needs a tool, such as `add 100 and 200`. Confirm the CLI reports planner `gemini` and `live API call succeeded: True`, and that the tool result is shown. This verifies a real model request that returned a structured tool call and the app's subsequent tool execution. Model availability for a particular key can only be verified by such a successful live request.

The 15-case evaluation covers calculator, knowledge search, report generation, multi-step planning, tool selection, permanent and retryable failures, retry limits, invalid input, JSON persistence, resume, approval, rejection, idempotency, and untrusted tool output. The last previously verified baseline before the Gemini migration was 40 passing tests; this is not a result for the current Gemini changes. Report the latest run rather than relying on that baseline.

## Logging

Logs are written to `logs/assistant.log`. They record task creation, planning, tool execution/failure, retries, approval decisions, resume, and completion. Credentials and tool arguments are not logged.

## Known limitations

- The deterministic planner supports a limited set of natural-language patterns.
- Gemini live availability and tool calling require a valid API key, network access, and an actual successful request.
- No live Gemini request is claimed based on configuration or mocked tests.
- Email and file deletion remain mock actions.
- JSON persistence is intended for a local single-user app and does not provide multi-process locking or distributed consistency.
- Exactly-once execution of real external side effects depends on idempotency support from the external service.
