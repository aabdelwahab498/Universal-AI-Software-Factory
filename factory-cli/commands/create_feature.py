from typing import Optional
from engine.command_runner import CommandRunner

def execute_create_feature(runner: CommandRunner, feature_name: str, project_name: Optional[str] = None) -> None:
    print(f"Creating execution plan for feature '{feature_name}'...")
    res = runner.create_feature(feature_name, project_name)
    print("==================================================")
    print(f"Status:       SUCCESS")
    print(f"Feature:      {res['feature_name']}")
    print(f"Plan File:    {res['plan_file']}")
    print("Assigned Routing Agents:")
    for agent in res['assigned_agents']:
        print(f"  - {agent}")
    print("==================================================")
