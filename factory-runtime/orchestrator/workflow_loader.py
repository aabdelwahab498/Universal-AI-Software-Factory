from pathlib import Path
from typing import Dict, Any, List, Optional
from models.execution import Workflow, Task, TaskStatus

class RuntimeWorkflowLoader:
    def __init__(self, workflows_dir: Optional[Path] = None):
        if workflows_dir is None:
            root_dir = Path(__file__).resolve().parent.parent.parent
            workflows_dir = root_dir / "factory-core" / "workflows"
        self.workflows_dir = Path(workflows_dir)

    def list_available_workflows(self) -> List[str]:
        if not self.workflows_dir.exists():
            return []
        return sorted([f.stem for f in self.workflows_dir.glob("*.md")])

    def load_workflow_content(self, workflow_name: str) -> str:
        name = workflow_name if workflow_name.endswith(".md") else f"{workflow_name}.md"
        file_path = self.workflows_dir / name
        if not file_path.exists():
            raise FileNotFoundError(f"Workflow specification '{name}' not found in {self.workflows_dir}")
        return file_path.read_text(encoding="utf-8")

    def parse_workflow(self, workflow_name: str) -> Workflow:
        content = self.load_workflow_content(workflow_name)
        stem = workflow_name.replace(".md", "")
        
        tasks: List[Task] = []
        lines = content.splitlines()

        current_step = ""
        step_index = 1

        for line in lines:
            line_str = line.strip()
            # Detect step headers like "### Step 1: Contract Definition" or "1. Step Name"
            if line_str.startswith("### Step") or line_str.startswith("## Step") or (line_str.startswith("### ") and ":" in line_str):
                step_title = line_str.lstrip("#").strip()
                tasks.append(Task(
                    name=f"{stem}_step_{step_index}",
                    agent=self._infer_agent_from_step(step_title),
                    status=TaskStatus.PENDING,
                    payload={"title": step_title, "raw_line": line_str}
                ))
                step_index += 1

        # Fallback default workflow steps if markdown header parsing yields no step headers
        if not tasks:
            tasks = [
                Task(name=f"{stem}_init", agent="factory-orchestrator-agent", status=TaskStatus.PENDING, payload={"content": content[:200]}),
                Task(name=f"{stem}_review", agent="architect-agent", status=TaskStatus.PENDING, payload={}),
                Task(name=f"{stem}_exec", agent="qa-agent", status=TaskStatus.PENDING, payload={})
            ]

        return Workflow(name=stem, version="1.0.0", tasks=tasks)

    def _infer_agent_from_step(self, step_title: str) -> str:
        title_lower = step_title.lower()
        if "arch" in title_lower or "design" in title_lower or "adr" in title_lower:
            return "architect-agent"
        elif "db" in title_lower or "schema" in title_lower or "migration" in title_lower:
            return "database-agent"
        elif "back" in title_lower or "api" in title_lower or "c#" in title_lower:
            return "backend-agent"
        elif "front" in title_lower or "ui" in title_lower or "react" in title_lower:
            return "frontend-agent"
        elif "sec" in title_lower or "auth" in title_lower or "audit" in title_lower:
            return "security-agent"
        elif "qa" in title_lower or "test" in title_lower or "gate" in title_lower:
            return "qa-agent"
        elif "deploy" in title_lower or "docker" in title_lower or "release" in title_lower:
            return "factory-orchestrator-agent"
        return "factory-orchestrator-agent"
