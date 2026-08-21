import os
import json
from pathlib import Path
from typing import Dict, Any, List, Optional

class FactoryContext:
    def __init__(self, workspace_root: Optional[Path] = None):
        if workspace_root is None:
            # Resolve workspace root relative to this file
            self.workspace_root = Path(__file__).resolve().parent.parent.parent
        else:
            self.workspace_root = Path(workspace_root)
        
        self.config_path = self.workspace_root / "factory-cli" / "config" / "factory.yaml"
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        default_config = {
            "factory_version": "0.1.0",
            "paths": {
                "agents": "agents",
                "projects": "projects",
                "workflows": "factory-core/workflows"
            }
        }
        if not self.config_path.exists():
            return default_config
        
        try:
            import yaml  # type: ignore
            with open(self.config_path, "r", encoding="utf-8") as f:
                loaded = yaml.safe_load(f)
                return loaded if loaded else default_config
        except Exception:
            # Fallback simple parser for factory.yaml if pyyaml is not installed
            try:
                parsed = dict(default_config)
                parsed["paths"] = dict(default_config["paths"])
                content = self.config_path.read_text(encoding="utf-8")
                in_paths = False
                for line in content.splitlines():
                    line_str = line.strip()
                    if line_str.startswith("factory_version:"):
                        parsed["factory_version"] = line_str.split(":", 1)[1].strip().strip('"\'')
                    elif line_str.startswith("paths:"):
                        in_paths = True
                    elif in_paths and ":" in line_str and not line_str.startswith("#"):
                        k, v = line_str.split(":", 1)
                        parsed["paths"][k.strip()] = v.strip().strip('"\'')
                return parsed
            except Exception:
                return default_config

    @property
    def version(self) -> str:
        return self.config.get("factory_version", "0.1.0")

    @property
    def agents_dir(self) -> Path:
        rel_path = self.config.get("paths", {}).get("agents", "agents")
        p = Path(rel_path)
        return (self.workspace_root / p).resolve() if not p.is_absolute() else p

    @property
    def projects_dir(self) -> Path:
        rel_path = self.config.get("paths", {}).get("projects", "projects")
        p = Path(rel_path)
        return (self.workspace_root / p).resolve() if not p.is_absolute() else p

    @property
    def workflows_dir(self) -> Path:
        rel_path = self.config.get("paths", {}).get("workflows", "factory-core/workflows")
        p = Path(rel_path)
        return (self.workspace_root / p).resolve() if not p.is_absolute() else p

    def get_registered_agents(self) -> List[str]:
        agents = []
        if self.agents_dir.exists():
            for item in self.agents_dir.iterdir():
                if item.is_dir() and not item.name.startswith(".") and not item.name.startswith("_"):
                    agents.append(item.name)
        return sorted(agents)

    def get_registered_projects_count(self) -> int:
        registry_file = self.projects_dir / "registry.json"
        if not registry_file.exists():
            return 0
        try:
            with open(registry_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return len(data.get("projects", []))
        except Exception:
            return 0
