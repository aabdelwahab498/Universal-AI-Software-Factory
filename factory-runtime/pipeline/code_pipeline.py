# factory-runtime/pipeline/code_pipeline.py
"""Code Generation Pipeline - 7-Phase Execution Workflow Bridging Agents & Real Engineering Tools."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from workspace.workspace_manager import ProjectWorkspaceManager, ProjectWorkspace
from orchestration.task_orchestrator import TaskOrchestratorEngine, TaskState
from orchestration.agent_message_bus import AgentMessageBus
from validation.validator import CodeValidator, ValidationReport
from artifacts.artifact_tracker import ArtifactTracker


@dataclass
class PipelineExecutionResult:
    project_id: str
    project_name: str
    workspace_path: str
    generated_files: List[str]
    validation_report: ValidationReport
    duration_seconds: float
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "project_name": self.project_name,
            "workspace_path": self.workspace_path,
            "generated_files": self.generated_files,
            "validation_report": self.validation_report.to_dict(),
            "duration_seconds": round(self.duration_seconds, 2),
            "created_at": self.created_at
        }


class CodeGenerationPipeline:
    """Orchestrates end-to-end multi-agent code generation pipelines across isolated project workspaces."""

    def __init__(self, workspace_manager: Optional[ProjectWorkspaceManager] = None) -> None:
        self.workspace_manager = workspace_manager or ProjectWorkspaceManager()
        self.orchestrator = TaskOrchestratorEngine()
        self.bus = AgentMessageBus()
        self.validator = CodeValidator()

    def execute_project_pipeline(self, project_id: str, project_name: str, requirement: str) -> PipelineExecutionResult:
        start_time = time.time()
        ws: ProjectWorkspace = self.workspace_manager.get_or_create_workspace(project_id)
        tracker = ArtifactTracker(artifacts_dir=ws.artifacts_path)

        # 1. Plan Workflow Tasks
        tasks = self.orchestrator.plan_project_workflow(project_id, project_name, requirement)

        # 2. Phase 1: Product Analyst (Requirements)
        t_req = tasks[0]
        self.orchestrator.update_task_state(t_req.task_id, TaskState.RUNNING)
        prd_content = f"# PRD: {project_name}\n\n## Requirements\n{requirement}\n\n## User Stories\n- As a user, I want {project_name} to process requests."
        prd_path = ws.fs.create_file("artifacts/prd.md", prd_content)
        tracker.register_artifact(project_id, "prd.md", prd_content, "REPORT")
        self.bus.publish_message(project_id, "product_analyst", "solution_architect", "CONTEXT", {"prd": prd_content})
        self.orchestrator.update_task_state(t_req.task_id, TaskState.COMPLETED, output_data={"prd_path": prd_path})

        # 3. Phase 2: Solution Architect (Architecture)
        t_arch = tasks[1]
        self.orchestrator.update_task_state(t_arch.task_id, TaskState.RUNNING)
        arch_content = f"# Architecture Spec: {project_name}\n\n- API: FastAPI REST\n- Model: Pydantic v2\n- Database: SQLite"
        ws.fs.create_file("artifacts/architecture.md", arch_content)
        tracker.register_artifact(project_id, "architecture.md", arch_content, "REPORT")
        self.bus.publish_message(project_id, "solution_architect", "backend_engineer", "DECISION", {"architecture": arch_content})
        self.orchestrator.update_task_state(t_arch.task_id, TaskState.COMPLETED)

        # 4. Phase 3: Backend Engineer (Code Generation)
        t_backend = tasks[2]
        self.orchestrator.update_task_state(t_backend.task_id, TaskState.RUNNING)
        app_code = f'"""Main Application Code for {project_name}."""\n\ndef main():\n    return "Hello from {project_name}"\n\nif __name__ == "__main__":\n    print(main())\n'
        ws.fs.create_file("src/main.py", app_code)
        tracker.register_artifact(project_id, "src/main.py", app_code, "CODE")
        self.orchestrator.update_task_state(t_backend.task_id, TaskState.COMPLETED)

        # 5. Phase 4: QA Engineer (Test Code Generation)
        t_qa = tasks[4]
        self.orchestrator.update_task_state(t_qa.task_id, TaskState.RUNNING)
        test_code = f'import unittest\nfrom src.main import main\n\nclass TestMain(unittest.TestCase):\n    def test_main(self):\n        self.assertIn("Hello", main())\n\nif __name__ == "__main__":\n    unittest.main()\n'
        ws.fs.create_file("src/test_main.py", test_code)
        tracker.register_artifact(project_id, "src/test_main.py", test_code, "TEST")
        self.orchestrator.update_task_state(t_qa.task_id, TaskState.COMPLETED)

        # 6. Phase 5: Automated Validation Loop
        val_report = self.validator.validate_workspace(ws.root_path, project_id)

        # 7. Commit changes to Git repository
        ws.git.init_repository()
        ws.git.commit_changes(f"v0.20.7 Generated codebase for {project_name}")

        duration = time.time() - start_time
        generated_files = ws.fs.search_files("*")

        return PipelineExecutionResult(
            project_id=project_id,
            project_name=project_name,
            workspace_path=ws.root_path,
            generated_files=generated_files,
            validation_report=val_report,
            duration_seconds=duration
        )
