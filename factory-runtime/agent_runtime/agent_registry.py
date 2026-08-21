import re
import datetime
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional
from interfaces.base import BaseAgent

@dataclass
class AgentMetadata:
    id: str
    name: str
    version: str = "1.0.0"
    description: str = ""
    role: str = "general_agent"
    capabilities: List[str] = field(default_factory=list)
    permissions: Dict[str, List[str]] = field(default_factory=dict)
    priority: int = 50
    supported_tasks: List[str] = field(default_factory=list)
    supported_projects: List[str] = field(default_factory=list)
    health: str = "HEALTHY"
    status: str = "REGISTERED"
    manifest_path: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentMetadata":
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            version=data.get("version", "1.0.0"),
            description=data.get("description", ""),
            role=data.get("role", "general_agent"),
            capabilities=data.get("capabilities", []),
            permissions=data.get("permissions", {}),
            priority=data.get("priority", 50),
            supported_tasks=data.get("supported_tasks", []),
            supported_projects=data.get("supported_projects", []),
            health=data.get("health", "HEALTHY"),
            status=data.get("status", "REGISTERED"),
            manifest_path=data.get("manifest_path"),
            created_at=data.get("created_at", datetime.datetime.now(datetime.timezone.utc).isoformat())
        )


class DynamicAgentInstance(BaseAgent):
    """Generic runtime wrapper for dynamically discovered agents."""
    def __init__(self, agent_name: str, metadata: AgentMetadata, manifest_path: Optional[Path] = None):
        super().__init__(agent_name, manifest_path)
        self.metadata = metadata

    async def execute_task(self, task_input: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "COMPLETED",
            "agent_id": self.metadata.id,
            "agent_name": self.agent_name,
            "output": f"Executed task '{task_input.get('node_name', 'task')}' by agent '{self.agent_name}'",
            "logs": [f"[{datetime.datetime.now(datetime.timezone.utc).isoformat()}] Agent {self.agent_name} executed task successfully"]
        }


class AgentRegistry:
    def __init__(self, agents_dir: Optional[Path] = None):
        if agents_dir is None:
            root_dir = Path(__file__).resolve().parent.parent.parent
            agents_dir = root_dir / "agents"
        self.agents_dir = Path(agents_dir)
        self._metadata_store: Dict[str, AgentMetadata] = {}
        self._instances: Dict[str, BaseAgent] = {}

    def discover_agents(self) -> List[AgentMetadata]:
        """
        Scans workspace agents/ directory to dynamically register agent definitions.
        No hardcoded agent list.
        """
        discovered = []
        if not self.agents_dir.exists():
            return discovered

        for md_file in self.agents_dir.glob("*.md"):
            agent_id = md_file.stem
            metadata = self._parse_agent_markdown(md_file)
            self._metadata_store[agent_id] = metadata
            self._instances[agent_id] = DynamicAgentInstance(metadata.name, metadata, md_file)
            discovered.append(metadata)

        return discovered

    def register_agent(self, metadata: AgentMetadata, instance: Optional[BaseAgent] = None) -> None:
        self._metadata_store[metadata.id] = metadata
        if instance:
            self._instances[metadata.id] = instance
        else:
            self._instances[metadata.id] = DynamicAgentInstance(metadata.name, metadata)

    def get_agent_metadata(self, agent_id: str) -> Optional[AgentMetadata]:
        return self._metadata_store.get(agent_id)

    def get_agent_instance(self, agent_id: str) -> Optional[BaseAgent]:
        return self._instances.get(agent_id)

    def list_all_agents(self) -> List[AgentMetadata]:
        return list(self._metadata_store.values())

    def unregister_agent(self, agent_id: str) -> bool:
        meta_removed = self._metadata_store.pop(agent_id, None)
        inst_removed = self._instances.pop(agent_id, None)
        return meta_removed is not None or inst_removed is not None

    def _parse_agent_markdown(self, path: Path) -> AgentMetadata:
        content = path.read_text(encoding="utf-8")
        agent_id = path.stem
        
        name_match = re.search(r"#\s+(.+)", content)
        name = name_match.group(1).strip() if name_match else agent_id

        desc = ""
        lines = [l.strip() for l in content.splitlines() if l.strip()]
        if len(lines) > 1:
            desc = lines[1]

        capabilities = self._infer_capabilities(agent_id, content)

        permissions = {
            "read_paths": [f"projects/*", f"agents/{agent_id}.md", "contracts/*"],
            "write_paths": [f"projects/*", "artifacts/*"],
            "forbidden_paths": ["/etc/*", "C:\\Windows\\*"]
        }

        return AgentMetadata(
            id=agent_id,
            name=name,
            version="1.0.0",
            description=desc,
            role=agent_id,
            capabilities=capabilities,
            permissions=permissions,
            priority=75 if "architect" in agent_id or "security" in agent_id else 50,
            supported_tasks=["*"],
            supported_projects=["*"],
            health="HEALTHY",
            status="REGISTERED",
            manifest_path=str(path)
        )

    def _infer_capabilities(self, agent_id: str, content: str) -> List[str]:
        caps = [agent_id]
        id_lower = agent_id.lower()
        if "arch" in id_lower:
            caps.extend(["architecture_design", "adr_generation", "system_blueprint"])
        elif "back" in id_lower:
            caps.extend(["backend_development", "aspnet_core", "api_design"])
        elif "front" in id_lower or "flutter" in id_lower:
            caps.extend(["frontend_development", "ui_components", "react_typescript"])
        elif "db" in id_lower or "database" in id_lower:
            caps.extend(["database_migrations", "sql_schema", "orm_mapping"])
        elif "sec" in id_lower:
            caps.extend(["security_audit", "vulnerability_scan", "compliance_check"])
        elif "qa" in id_lower or "test" in id_lower:
            caps.extend(["quality_assurance", "unit_testing", "integration_testing"])
        return caps
