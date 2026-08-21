import fnmatch
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class AgentPermissions:
    read_paths: List[str] = field(default_factory=lambda: ["*"])
    write_paths: List[str] = field(default_factory=lambda: ["projects/*", "artifacts/*"])
    execute_paths: List[str] = field(default_factory=lambda: ["projects/*"])
    forbidden_paths: List[str] = field(default_factory=lambda: ["/etc/*", "C:\\Windows\\*"])

    def to_dict(self) -> Dict[str, Any]:
        return {
            "read_paths": self.read_paths,
            "write_paths": self.write_paths,
            "execute_paths": self.execute_paths,
            "forbidden_paths": self.forbidden_paths
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentPermissions":
        return cls(
            read_paths=data.get("read_paths", ["*"]),
            write_paths=data.get("write_paths", ["projects/*", "artifacts/*"]),
            execute_paths=data.get("execute_paths", ["projects/*"]),
            forbidden_paths=data.get("forbidden_paths", ["/etc/*", "C:\\Windows\\*"])
        )


class PermissionDeniedError(Exception):
    """Raised when an agent attempts a path operation violating its permissions."""
    pass


class PermissionManager:
    def __init__(self):
        self._agent_permissions: Dict[str, AgentPermissions] = {}

    def set_agent_permissions(self, agent_id: str, permissions: AgentPermissions) -> None:
        self._agent_permissions[agent_id] = permissions

    def get_agent_permissions(self, agent_id: str) -> AgentPermissions:
        return self._agent_permissions.get(agent_id, AgentPermissions())

    def validate_path_access(self, agent_id: str, target_path: str, action: str = "read") -> bool:
        """
        Validates if target_path is allowed for action ('read', 'write', 'execute').
        Checks forbidden_paths first.
        """
        perms = self.get_agent_permissions(agent_id)

        # Normalize path delimiters for glob matching
        normalized = target_path.replace("\\", "/")

        # 1. Check forbidden paths
        for forbidden in perms.forbidden_paths:
            norm_forb = forbidden.replace("\\", "/")
            if fnmatch.fnmatch(normalized, norm_forb) or normalized.startswith(norm_forb.rstrip("*")):
                raise PermissionDeniedError(f"Agent '{agent_id}' is forbidden from accessing path '{target_path}'")

        # 2. Check action permissions
        allowed_patterns = []
        if action == "read":
            allowed_patterns = perms.read_paths
        elif action == "write":
            allowed_patterns = perms.write_paths
        elif action == "execute":
            allowed_patterns = perms.execute_paths

        if "*" in allowed_patterns:
            return True

        for pattern in allowed_patterns:
            norm_pattern = pattern.replace("\\", "/")
            if fnmatch.fnmatch(normalized, norm_pattern) or normalized.startswith(norm_pattern.rstrip("*")):
                return True

        raise PermissionDeniedError(f"Agent '{agent_id}' lacks '{action}' permission for path '{target_path}'")
