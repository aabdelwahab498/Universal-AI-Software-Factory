"""
Runtime Verification Result Models (v1.0.0)
Defines structured result classes for L0-L7 runtime verification levels.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, List, Optional


class RuntimeLevelStatus(str, Enum):
    PROVEN = "PROVEN"
    PARTIALLY_PROVEN = "PARTIALLY_PROVEN"
    UNPROVEN = "UNPROVEN"
    ENVIRONMENT_GAP = "ENVIRONMENT_GAP"
    FAILED = "FAILED"
    NOT_APPLICABLE = "NOT_APPLICABLE"


@dataclass
class ProcessStartupResult:
    status: RuntimeLevelStatus
    command: List[str]
    working_dir: str
    pid: Optional[int] = None
    exit_code: Optional[int] = None
    port: Optional[int] = None
    duration_seconds: float = 0.0
    stdout: str = ""
    stderr: str = ""
    error_message: str = ""
    artifact_path: Optional[str] = None
    artifact_sha256: Optional[str] = None
    port_ownership_proven: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "command": self.command,
            "working_dir": self.working_dir,
            "pid": self.pid,
            "exit_code": self.exit_code,
            "port": self.port,
            "duration_seconds": round(self.duration_seconds, 4),
            "stdout": self.stdout[:1000] if self.stdout else "",
            "stderr": self.stderr[:1000] if self.stderr else "",
            "error_message": self.error_message,
            "artifact_path": self.artifact_path,
            "artifact_sha256": self.artifact_sha256,
            "port_ownership_proven": self.port_ownership_proven,
        }


@dataclass
class HttpRuntimeResult:
    status: RuntimeLevelStatus
    endpoint: str
    method: str = "GET"
    status_code: Optional[int] = None
    response_body: str = ""
    latency_ms: float = 0.0
    headers: Dict[str, str] = field(default_factory=dict)
    error_message: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status.value,
            "endpoint": self.endpoint,
            "method": self.method,
            "status_code": self.status_code,
            "response_body": self.response_body[:1000] if self.response_body else "",
            "latency_ms": round(self.latency_ms, 2),
            "headers": self.headers,
            "error_message": self.error_message,
        }


@dataclass
class DatabaseRuntimeResult:
    engine: str
    status: RuntimeLevelStatus
    host: str = "127.0.0.1"
    port: int = 0
    connection_proven: bool = False
    schema_created: bool = False
    query_executed: bool = False
    records_modified: int = 0
    duration_seconds: float = 0.0
    error_message: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "engine": self.engine,
            "status": self.status.value,
            "host": self.host,
            "port": self.port,
            "connection_proven": self.connection_proven,
            "schema_created": self.schema_created,
            "query_executed": self.query_executed,
            "records_modified": self.records_modified,
            "duration_seconds": round(self.duration_seconds, 4),
            "error_message": self.error_message,
        }


@dataclass
class MasterRuntimeVerificationResult:
    project_name: str
    l0_spec_validation: RuntimeLevelStatus = RuntimeLevelStatus.PROVEN
    l1_generation_verification: RuntimeLevelStatus = RuntimeLevelStatus.PROVEN
    l2_static_build: RuntimeLevelStatus = RuntimeLevelStatus.PARTIALLY_PROVEN
    l3_process_startup: RuntimeLevelStatus = RuntimeLevelStatus.UNPROVEN
    l4_live_http: RuntimeLevelStatus = RuntimeLevelStatus.UNPROVEN
    l5_sqlite: RuntimeLevelStatus = RuntimeLevelStatus.UNPROVEN
    l5_postgresql: RuntimeLevelStatus = RuntimeLevelStatus.ENVIRONMENT_GAP
    l5_sqlserver: RuntimeLevelStatus = RuntimeLevelStatus.ENVIRONMENT_GAP
    l6_full_e2e: RuntimeLevelStatus = RuntimeLevelStatus.UNPROVEN
    l7_container: RuntimeLevelStatus = RuntimeLevelStatus.UNPROVEN
    process_result: Optional[ProcessStartupResult] = None
    http_result: Optional[HttpRuntimeResult] = None
    db_results: Dict[str, DatabaseRuntimeResult] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_name": self.project_name,
            "levels": {
                "L0_spec_validation": self.l0_spec_validation.value,
                "L1_generation_verification": self.l1_generation_verification.value,
                "L2_static_build": self.l2_static_build.value,
                "L3_process_startup": self.l3_process_startup.value,
                "L4_live_http": self.l4_live_http.value,
                "L5_sqlite": self.l5_sqlite.value,
                "L5_postgresql": self.l5_postgresql.value,
                "L5_sqlserver": self.l5_sqlserver.value,
                "L6_full_e2e": self.l6_full_e2e.value,
                "L7_container": self.l7_container.value,
            },
            "process_result": self.process_result.to_dict() if self.process_result else None,
            "http_result": self.http_result.to_dict() if self.http_result else None,
            "db_results": {k: v.to_dict() for k, v in self.db_results.items()},
            "errors": self.errors,
        }
