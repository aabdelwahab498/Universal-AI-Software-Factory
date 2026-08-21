import sys
from typing import Optional
from pathlib import Path
from engine.command_runner import CommandRunner

def execute_status(runner: CommandRunner) -> None:
    res = runner.get_status()
    print("==================================================")
    print(f"Factory Version:   {res['factory_version']}")
    print(f"Current Projects:  {res['projects_count']} project(s)")
    if res['current_projects']:
        for p in res['current_projects']:
            print(f"  - {p}")
    print(f"Registered Agents: {res['agents_count']} agent(s)")
    if res['registered_agents']:
        for a in res['registered_agents']:
            print(f"  - {a}")
    print(f"Health Status:     {res['health_status']}")
    print("==================================================")
