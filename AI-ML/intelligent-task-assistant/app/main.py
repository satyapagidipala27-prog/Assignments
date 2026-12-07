from app.agent.graph import IntelligentTaskAgent


def _show_task(result: dict) -> None:
    print("Task ID:", result["task_id"])
    print("Status:", result["status"])
    print("Execution step:", result.get("execution_step"))
    for item in result.get("progress", []):
        print("-", item)
    if result.get("pending_approval"):
        print("Pending approval:", result["pending_approval"]["action"])
    print("Response:", result.get("final_response"))


def main() -> None:
    agent = IntelligentTaskAgent()
    saved_tasks = agent.list_tasks()
    diagnostics = agent.configured_model()
    print("Intelligent Task Assistant")
    print(f"Loaded {len(saved_tasks)} saved task(s) from JSON.")
    print(
        f"Provider: {diagnostics['provider']}; configured model: {diagnostics['model']}; "
        f"live API verified: {diagnostics['live_call_succeeded']}"
    )
    print("Commands: list | show <id> | resume <id> | approve <id> | reject <id> [reason] | quit")

    while True:
        try:
            entered = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return
        if not entered:
            continue
        command, _, remainder = entered.partition(" ")
        command = command.lower()
        if command in {"quit", "exit"}:
            print("Goodbye.")
            return
        if command == "list":
            tasks = agent.list_tasks()
            if not tasks:
                print("No saved tasks.")
                continue
            for task in tasks:
                print(task["task_id"], task["status"], "-", task.get("original_request", task["user_request"]))
            continue
        if command in {"show", "resume", "approve", "reject"}:
            task_id, _, reason = remainder.partition(" ")
            if not task_id:
                print(f"Usage: {command} <task-id>")
                continue
            try:
                if command == "show":
                    result = agent.database.load_task(task_id)
                    if result:
                        _show_task(result)
                    else:
                        print("Task not found.")
                elif command == "resume":
                    result = agent.resume(task_id)
                    if result:
                        _show_task(result)
                    else:
                        print("Task not found.")
                elif command == "approve":
                    _show_task(agent.approve(task_id, approved=True))
                else:
                    _show_task(agent.approve(task_id, approved=False, reason=reason or "Rejected by user"))
            except ValueError as exc:
                print("Action not completed:", exc)
            continue

        result = agent.run(entered)
        _show_task(result)
        model_status = agent.configured_model()
        print(
            f"Planner: {model_status['planning_mode']}; provider: {model_status['provider']}; "
            f"model: {model_status['model']}; live API call succeeded: "
            f"{model_status['live_call_succeeded']}"
        )


if __name__ == "__main__":
    main()
