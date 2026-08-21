import datetime
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional

@dataclass
class ProjectModel:
    name: str
    path: str
    stack: List[str] = field(default_factory=list)
    status: str = "active"
    version: str = "0.1.0"
    created: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())
    last_activity: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())
    agents: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProjectModel":
        return cls(
            name=data.get("name", ""),
            path=data.get("path", ""),
            stack=data.get("stack", []),
            status=data.get("status", "active"),
            version=data.get("version", "0.1.0"),
            created=data.get("created", datetime.datetime.now(datetime.timezone.utc).isoformat()),
            last_activity=data.get("last_activity", datetime.datetime.now(datetime.timezone.utc).isoformat()),
            agents=data.get("agents", [])
        )
