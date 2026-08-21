# Agent Tooling & Execution Environment Guide (v0.20.7 Executable Workforce Engine)

## Overview

The **Agent Tooling & Real Execution Environment (v0.20.7)** transforms the Universal AI Software Factory into an **Executable Engineering Workforce**. Agents operate with concrete hands: file operations, Git version control, terminal command execution inside isolated sandboxes, automated syntax/testing validation loops, and versioned artifact tracking.

## Architecture

```
                          Code Generation Pipeline (`code_pipeline.py`)
                                       │
 ┌──────────────────────┬──────────────┴───────────────┬────────────────────────┐
 │ Tools Subsystem      │ Workspace Manager            │ Sandbox Engine         │ Validation & Artifacts │
 │ (`factory-runtime/   │ (`workspace_manager.py`)     │ (`sandbox_engine.py`)  │ (`validator.py`,       │
 │  tools/`)            │                              │                        │  `artifact_tracker.py`)│
 └──────────────────────┴──────────────────────────────┴────────────────────────┴────────────────────────┘
```

## 1. Unified Agent Tools

- **File System Tool (`FileSystemTool`)**: Restricted file operations (`create_file`, `read_file`, `modify_file`, `delete_file`, `search_files`).
- **Git Tool (`GitTool`)**: Repository initialization, branching, committing, and log inspection (`init_repository`, `create_branch`, `commit_changes`, `inspect_history`).
- **Terminal Tool (`TerminalTool`)**: Command execution with timeout protection and stdout/stderr capture (`execute_command`).

```python
from tools import FileSystemTool, GitTool, TerminalTool

fs = FileSystemTool(root_dir="/path/to/workspace")
fs.create_file("src/app.py", "print('Hello World')")

git = GitTool(repo_dir="/path/to/workspace")
git.init_repository()
git.commit_changes("Initial commit")
```

## 2. Isolated Project Workspaces

Each project is provisioned under `factory-engineering/data/workspaces/{project_id}/` with dedicated directory layout:

```
workspaces/{project_id}/
├── src/           # Source code files
├── artifacts/     # Versioned build outputs & reports
├── logs/          # Execution logs & stdout capture
└── history/       # Execution history JSON logs
```

## 3. Secure Execution Sandbox

`ExecutionSandbox` isolates command execution, enforces memory and timeout boundaries (default 30s), and blocks forbidden command patterns (`rm -rf /`, `mkfs`):

```python
from sandbox import ExecutionSandbox

sandbox = ExecutionSandbox(workspace_root="/path/to/workspace")
res = sandbox.run_isolated_command("python -m unittest discover")
print("Exit code:", res.exit_code)
```

## 4. End-to-End Code Pipeline

```python
from pipeline import CodeGenerationPipeline

pipeline = CodeGenerationPipeline()
res = pipeline.execute_project_pipeline(
    project_id="proj-mishkat",
    project_name="Mishkat Engine",
    requirement="Build REST API server with unit tests"
)

print("Generated files:", res.generated_files)
print("Validation result:", res.validation_report.is_valid)
```
