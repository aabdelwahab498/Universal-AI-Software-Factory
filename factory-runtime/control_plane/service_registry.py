import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

@dataclass
class ServiceRecord:
    service_id: str
    version: str
    status: str = "healthy"  # healthy, degraded, unhealthy, offline
    capabilities: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    last_heartbeat: float = field(default_factory=time.time)

class ServiceRegistry:
    """
    Dynamic service discovery and registry system for tracking runtime subsystem engines.
    """
    def __init__(self):
        self._services: Dict[str, ServiceRecord] = {}

    def register_service(
        self,
        service_id: str,
        version: str,
        capabilities: Optional[List[str]] = None,
        dependencies: Optional[List[str]] = None,
        status: str = "healthy"
    ) -> ServiceRecord:
        rec = ServiceRecord(
            service_id=service_id,
            version=version,
            status=status,
            capabilities=capabilities or [],
            dependencies=dependencies or []
        )
        self._services[service_id] = rec
        return rec

    def update_status(self, service_id: str, status: str) -> bool:
        rec = self._services.get(service_id)
        if rec:
            rec.status = status
            rec.last_heartbeat = time.time()
            return True
        return False

    def get_service(self, service_id: str) -> Optional[ServiceRecord]:
        return self._services.get(service_id)

    def list_services(self) -> List[ServiceRecord]:
        return list(self._services.values())
