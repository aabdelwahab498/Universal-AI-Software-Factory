"""
Delivery Preparation Engine (v1.0.0)
Packages completed transformations into structured delivery packages with metadata, audit logs, and rollback points.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.execution.models import ExecutionEvent, RollbackResult
from mobile_factory.validation.models import ValidationGateResult


class DeliveryPackageBuilder:
    """Builder component constructing delivery packages for verified code changes."""

    def build_package(
        self,
        project_name: str,
        plan_id: str,
        applied_files: List[str],
        gate_result: ValidationGateResult,
        audit_events: List[ExecutionEvent],
        rollback_point_id: str
    ) -> Dict[str, Any]:
        """Constructs a delivery package JSON dictionary."""
        return {
            "project": project_name,
            "plan_id": plan_id,
            "applied_files_count": len(applied_files),
            "applied_files": applied_files,
            "validation": gate_result.to_dict(),
            "audit": [e.to_dict() for e in audit_events],
            "rollback_point": rollback_point_id,
            "delivery_status": "READY_FOR_COMMITTING" if gate_result.gate_passed else "BLOCKED"
        }
