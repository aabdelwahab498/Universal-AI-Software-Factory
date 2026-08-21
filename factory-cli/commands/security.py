from typing import Optional
from engine.command_runner import CommandRunner

def execute_security(runner: CommandRunner, project_name: Optional[str] = None) -> None:
    print("Initiating Security Audit via security-agent...")
    res = runner.run_security_audit(project_name)
    print("==================================================")
    print(f"Status:       SUCCESS")
    print(f"Target:       {res['target']}")
    print(f"Auditor:      {res['agent']}")
    print(f"Verdict:      {res['verdict']}")
    print(f"Report File:  {res['report_file']}")
    print("==================================================")
