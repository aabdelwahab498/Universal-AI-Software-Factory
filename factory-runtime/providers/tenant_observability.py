# factory-runtime/providers/tenant_observability.py
"""
Tenant-Aware Operational Observability & Incident Governance Engine (v0.19.1 Step 4.5.3).
Provides correlation context tracking (request_id, execution_id, task_id, tenant_id, provider_id),
tenant-isolated operational telemetry event collection, secret redaction, and incident governance.
"""

from __future__ import annotations
import re
import time
import enum
import uuid
import threading
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field


class EventSeverity(str, enum.Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class IncidentStatus(str, enum.Enum):
    OPEN = "OPEN"
    INVESTIGATING = "INVESTIGATING"
    MITIGATED = "MITIGATED"
    RESOLVED = "RESOLVED"


@dataclass
class CorrelationContext:
    """Stable correlation context across the execution lifecycle."""
    request_id: str = field(default_factory=lambda: f"req-{uuid.uuid4().hex[:8]}")
    execution_id: str = field(default_factory=lambda: f"exec-{uuid.uuid4().hex[:8]}")
    task_id: str = ""
    tenant_id: str = "TNT-DEFAULT"
    provider_id: str = "unknown"

    def to_dict(self) -> Dict[str, str]:
        return {
            "request_id": self.request_id,
            "execution_id": self.execution_id,
            "task_id": self.task_id,
            "tenant_id": self.tenant_id,
            "provider_id": self.provider_id
        }


@dataclass
class OperationalEvent:
    """Tenant-scoped operational telemetry event."""
    event_id: str
    tenant_id: str
    execution_id: str
    task_id: str
    event_type: str
    severity: EventSeverity
    status: str
    correlation_id: str
    timestamp: float
    details: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": self.event_id,
            "tenant_id": self.tenant_id,
            "execution_id": self.execution_id,
            "task_id": self.task_id,
            "event_type": self.event_type,
            "severity": self.severity.value,
            "status": self.status,
            "correlation_id": self.correlation_id,
            "timestamp": self.timestamp,
            "details": self.details
        }


@dataclass
class TenantIncident:
    """Tenant-scoped operational incident event."""
    incident_id: str
    tenant_id: str
    title: str
    severity: EventSeverity
    status: IncidentStatus
    correlation_id: str
    timestamp: float
    details: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "incident_id": self.incident_id,
            "tenant_id": self.tenant_id,
            "title": self.title,
            "severity": self.severity.value,
            "status": self.status.value,
            "correlation_id": self.correlation_id,
            "timestamp": self.timestamp,
            "details": self.details
        }


class TenantObservabilityEngine:
    """
    Canonical tenant-scoped operational observability & incident governance engine.
    Ensures secret redaction at telemetry boundaries and enforces strict tenant isolation.
    """

    _instance: Optional["TenantObservabilityEngine"] = None
    _lock = threading.Lock()

    SECRET_PATTERNS = [
        re.compile(r"sk-[a-zA-Z0-9_-]{20,}"),
        re.compile(r"AIzaSy[a-zA-Z0-9_-]{20,}"),
        re.compile(r"Bearer\s+[a-zA-Z0-9_\-\.]{20,}"),
        re.compile(r"api[-_]?key\s*[:=]\s*['\"]?[a-zA-Z0-9_-]{16,}['\"]?", re.IGNORECASE),
    ]

    def __init__(self) -> None:
        self._tenant_events: Dict[str, List[OperationalEvent]] = {}
        self._tenant_incidents: Dict[str, List[TenantIncident]] = {}
        self._system_events: List[OperationalEvent] = []

    @classmethod
    def get_instance(cls) -> "TenantObservabilityEngine":
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance

    @classmethod
    def reset(cls) -> None:
        with cls._lock:
            cls._instance = cls()

    def _redact_secrets(self, data: Any) -> Any:
        """Recursively scans and redacts raw provider credentials from telemetry dictionaries/strings."""
        if isinstance(data, str):
            masked = data
            for pat in self.SECRET_PATTERNS:
                masked = pat.sub("[REDACTED_SECRET]", masked)
            return masked
        elif isinstance(data, dict):
            return {k: self._redact_secrets(v) for k, v in data.items() if k.lower() not in ("api_key", "secret", "bearer", "authorization")}
        elif isinstance(data, list):
            return [self._redact_secrets(item) for item in data]
        return data

    def record_event(
        self,
        tenant_id: str,
        event_type: str,
        severity: EventSeverity,
        details: Dict[str, Any],
        context: Optional[CorrelationContext] = None
    ) -> OperationalEvent:
        """
        Records a safe operational telemetry event attributed to tenant_id.
        Automatically creates a TenantIncident for ERROR or CRITICAL events.
        """
        tid = tenant_id.strip() if tenant_id else "TNT-DEFAULT"
        ctx = context or CorrelationContext(tenant_id=tid)
        clean_details = self._redact_secrets(details)

        evt_id = f"evt-{uuid.uuid4().hex[:10]}"
        evt = OperationalEvent(
            event_id=evt_id,
            tenant_id=tid,
            execution_id=ctx.execution_id,
            task_id=ctx.task_id,
            event_type=event_type,
            severity=severity,
            status=clean_details.get("status", "ALLOWED"),
            correlation_id=ctx.request_id,
            timestamp=time.time(),
            details=clean_details
        )

        with self._lock:
            if tid == "TNT-SYSTEM":
                self._system_events.append(evt)
            else:
                if tid not in self._tenant_events:
                    self._tenant_events[tid] = []
                self._tenant_events[tid].append(evt)

            # Incident Governance auto-creation for failures/breaches
            if severity in (EventSeverity.ERROR, EventSeverity.CRITICAL):
                inc_id = f"inc-{uuid.uuid4().hex[:8]}"
                inc = TenantIncident(
                    incident_id=inc_id,
                    tenant_id=tid,
                    title=f"Incident: {event_type} on task {ctx.task_id or 'N/A'}",
                    severity=severity,
                    status=IncidentStatus.OPEN,
                    correlation_id=ctx.request_id,
                    timestamp=time.time(),
                    details=clean_details
                )
                if tid not in self._tenant_incidents:
                    self._tenant_incidents[tid] = []
                self._tenant_incidents[tid].append(inc)

        return evt

    def get_tenant_events(self, tenant_id: str, event_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieves operational events filtered by tenant identity."""
        if not tenant_id or tenant_id.strip() in ("TNT-UNKNOWN", "TNT-INVALID"):
            raise ValueError(f"Unknown or invalid tenant identity '{tenant_id}'.")

        tid = tenant_id.strip()
        with self._lock:
            evts = list(self._tenant_events.get(tid, []))

        if event_type:
            evts = [e for e in evts if e.event_type == event_type]

        return [e.to_dict() for e in evts]

    def get_tenant_incidents(self, tenant_id: str) -> List[Dict[str, Any]]:
        """Retrieves incident records filtered by tenant identity."""
        if not tenant_id or tenant_id.strip() in ("TNT-UNKNOWN", "TNT-INVALID"):
            raise ValueError(f"Unknown or invalid tenant identity '{tenant_id}'.")

        tid = tenant_id.strip()
        with self._lock:
            incs = list(self._tenant_incidents.get(tid, []))

        return [i.to_dict() for i in incs]

    def get_system_events(self, system_auth: bool = False) -> List[Dict[str, Any]]:
        if not system_auth:
            raise PermissionError("Privileged system authorization required to access global system telemetry.")
        with self._lock:
            return [e.to_dict() for e in self._system_events]

    def clear(self) -> None:
        with self._lock:
            self._tenant_events.clear()
            self._tenant_incidents.clear()
            self._system_events.clear()
