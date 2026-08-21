from typing import Optional
from engine.command_runner import CommandRunner

def execute_release(runner: CommandRunner, project_name: Optional[str] = None) -> None:
    print("Evaluating release readiness gates...")
    res = runner.run_release(project_name)
    print("==================================================")
    print(f"Status:       SUCCESS")
    print(f"Target:       {res['target']}")
    print(f"Version:      {res['version']}")
    print(f"Verdict:      {res['verdict']}")
    print(f"Report File:  {res['report_file']}")
    print("==================================================")
