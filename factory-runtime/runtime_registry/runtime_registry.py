import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Set

class RuntimeRegistry:
    def __init__(self, workspace_root: Optional[Path] = None):
        if workspace_root is None:
            root_dir = Path(__file__).resolve().parent.parent.parent
            workspace_root = root_dir
        self.workspace_root = Path(workspace_root)

        self._agents: Dict[str, Dict[str, Any]] = {}
        self._projects: Dict[str, Dict[str, Any]] = {}
        self._capabilities: Dict[str, Set[str]] = {}
        self._providers: Dict[str, Dict[str, Any]] = {}
        self._plugins: Dict[str, Dict[str, Any]] = {}

        self._discover_agents()
        self._discover_projects()

    def _discover_agents(self) -> None:
        agents_dir = self.workspace_root / "agents"
        if agents_dir.exists() and agents_dir.is_dir():
            for item in agents_dir.iterdir():
                if item.is_dir() and not item.name.startswith(".") and not item.name.startswith("_"):
                    agent_name = item.name
                    meta = {"name": agent_name, "path": str(item)}
                    self.register_agent(agent_name, meta)

    def _discover_projects(self) -> None:
        registry_file = self.workspace_root / "projects" / "registry.json"
        if registry_file.exists():
            try:
                with open(registry_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for p in data.get("projects", []):
                        name = p.get("name")
                        if name:
                            self.register_project(name, p)
            except Exception:
                pass

    # Agents
    def register_agent(self, name: str, metadata: Dict[str, Any]) -> None:
        self._agents[name.lower()] = metadata

    def get_agent(self, name: str) -> Optional[Dict[str, Any]]:
        return self._agents.get(name.lower())

    def list_agents(self) -> List[str]:
        return sorted(list(self._agents.keys()))

    # Projects
    def register_project(self, name: str, metadata: Dict[str, Any]) -> None:
        self._projects[name.lower()] = metadata

    def get_project(self, name: str) -> Optional[Dict[str, Any]]:
        return self._projects.get(name.lower())

    def list_projects(self) -> List[str]:
        return sorted(list(self._projects.keys()))

    # Capabilities
    def register_capability(self, capability_name: str, agent_names: List[str]) -> None:
        cap_key = capability_name.lower()
        if cap_key not in self._capabilities:
            self._capabilities[cap_key] = set()
        for a in agent_names:
            self._capabilities[cap_key].add(a.lower())

    def get_agents_for_capability(self, capability_name: str) -> List[str]:
        return sorted(list(self._capabilities.get(capability_name.lower(), set())))

    def list_capabilities(self) -> List[str]:
        return sorted(list(self._capabilities.keys()))

    # Providers
    def register_provider(self, name: str, metadata: Dict[str, Any]) -> None:
        self._providers[name.lower()] = metadata

    def get_provider(self, name: str) -> Optional[Dict[str, Any]]:
        return self._providers.get(name.lower())

    def list_providers(self) -> List[str]:
        return sorted(list(self._providers.keys()))

    # Plugins
    def register_plugin(self, name: str, metadata: Dict[str, Any]) -> None:
        self._plugins[name.lower()] = metadata

    def get_plugin(self, name: str) -> Optional[Dict[str, Any]]:
        return self._plugins.get(name.lower())

    def list_plugins(self) -> List[str]:
        return sorted(list(self._plugins.keys()))
