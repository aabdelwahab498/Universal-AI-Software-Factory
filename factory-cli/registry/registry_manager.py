import json
import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from .project_model import ProjectModel

class RegistryManager:
    def __init__(self, registry_file_path: Optional[Path] = None):
        if registry_file_path is None:
            # Default to projects/registry.json at workspace root
            root_dir = Path(__file__).resolve().parent.parent.parent
            registry_file_path = root_dir / "projects" / "registry.json"
        
        self.registry_file_path = Path(registry_file_path)
        self._ensure_registry_exists()

    def _ensure_registry_exists(self) -> None:
        if not self.registry_file_path.exists():
            self.registry_file_path.parent.mkdir(parents=True, exist_ok=True)
            self._save_raw({"projects": []})

    def _load_raw(self) -> Dict[str, Any]:
        try:
            with open(self.registry_file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, dict) or "projects" not in data:
                    return {"projects": []}
                return data
        except Exception:
            return {"projects": []}

    def _save_raw(self, data: Dict[str, Any]) -> None:
        with open(self.registry_file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def list_projects(self) -> List[ProjectModel]:
        raw = self._load_raw()
        return [ProjectModel.from_dict(p) for p in raw.get("projects", [])]

    def get_project(self, name: str) -> Optional[ProjectModel]:
        projects = self.list_projects()
        for p in projects:
            if p.name.lower() == name.lower():
                return p
        return None

    def register_project(
        self,
        name: str,
        path: str,
        stack: Optional[List[str]] = None,
        agents: Optional[List[str]] = None,
        status: str = "active",
        version: str = "0.1.0"
    ) -> ProjectModel:
        existing = self.get_project(name)
        now_str = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
        if existing:
            existing.path = path
            existing.stack = stack if stack is not None else existing.stack
            existing.agents = agents if agents is not None else existing.agents
            existing.status = status
            existing.version = version
            existing.last_activity = now_str
            self.update_project(name, path=path, stack=existing.stack, agents=existing.agents, status=status, version=version)
            return existing

        new_project = ProjectModel(
            name=name,
            path=path,
            stack=stack or [],
            status=status,
            version=version,
            created=now_str,
            last_activity=now_str,
            agents=agents or []
        )
        
        raw = self._load_raw()
        raw["projects"].append(new_project.to_dict())
        self._save_raw(raw)
        return new_project

    def remove_project(self, name: str) -> bool:
        raw = self._load_raw()
        initial_count = len(raw.get("projects", []))
        raw["projects"] = [p for p in raw.get("projects", []) if p.get("name", "").lower() != name.lower()]
        if len(raw["projects"]) < initial_count:
            self._save_raw(raw)
            return True
        return False

    def update_project(self, name: str, **kwargs) -> Optional[ProjectModel]:
        raw = self._load_raw()
        updated_model = None
        for i, p in enumerate(raw.get("projects", [])):
            if p.get("name", "").lower() == name.lower():
                for key, value in kwargs.items():
                    if value is not None and key in p:
                        p[key] = value
                p["last_activity"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
                updated_model = ProjectModel.from_dict(p)
                raw["projects"][i] = updated_model.to_dict()
                break
        
        if updated_model:
            self._save_raw(raw)
        return updated_model
