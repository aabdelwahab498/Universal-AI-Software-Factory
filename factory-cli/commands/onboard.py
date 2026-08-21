from engine.command_runner import CommandRunner

def execute_onboard(runner: CommandRunner, project_name: str) -> None:
    print(f"Onboarding project '{project_name}'...")
    res = runner.onboard_project(project_name)
    print("==================================================")
    print(f"Status:       {res['status'].upper()}")
    print(f"Project Name: {res['project_name']}")
    print(f"Directory:    {res['path']}")
    print("Memory Files Generated:")
    for f in res['files_created']:
        print(f"  - {f}")
    print("==================================================")
