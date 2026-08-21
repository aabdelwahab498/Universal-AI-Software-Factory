from pathlib import Path
from typing import Optional, Dict, Any

class WorkflowLoader:
    def __init__(self, workflows_dir: Optional[Path] = None):
        if workflows_dir is None:
            root_dir = Path(__file__).resolve().parent.parent.parent
            workflows_dir = root_dir / "factory-core" / "workflows"
        self.workflows_dir = Path(workflows_dir)

    def get_workflow_content(self, workflow_filename: str) -> str:
        if not workflow_filename.endswith(".md"):
            workflow_filename += ".md"
        
        file_path = self.workflows_dir / workflow_filename
        if not file_path.exists():
            return f"# Workflow {workflow_filename} Not Found\nTarget path: {file_path}"
        
        try:
            return file_path.read_text(encoding="utf-8")
        except Exception as e:
            return f"# Error loading workflow {workflow_filename}: {str(e)}"

    def list_available_workflows(self) -> list[str]:
        if not self.workflows_dir.exists():
            return []
        return [f.name for f in self.workflows_dir.glob("*.md")]
