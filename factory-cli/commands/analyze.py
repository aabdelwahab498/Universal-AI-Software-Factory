from engine.command_runner import CommandRunner

def execute_analyze(runner: CommandRunner, project_path: str) -> None:
    print(f"Analyzing project structure at '{project_path}'...")
    res = runner.analyze_project(project_path)
    if res.get("status") == "error":
        print(f"Error: {res.get('message')}")
        return

    print("==================================================")
    print(f"Status:       SUCCESS")
    print(f"Project Path: {res['project_path']}")
    print("Detected Stack Layers:")
    for layer, detected in res['detected_stack'].items():
        status_str = "DETECTED" if detected else "Not Detected"
        print(f"  - {layer}: {status_str}")
    print("Assigned Specialized Agents:")
    for agent in res['assigned_agents']:
        print(f"  - {agent}")
    print(f"Report Generated: {res['report_file']}")
    print("==================================================")
