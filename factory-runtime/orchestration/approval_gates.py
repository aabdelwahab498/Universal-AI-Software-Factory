# factory-runtime/orchestration/approval_gates.py
"""Human Approval Gates - Governance Checkpoints requiring Explicit Approval."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass, field


class ApprovalGateType(str, Enum):
    ARCHITECTURE = "ARCHITECTURE"
    SECURITY = "SECURITY"
    DEPLOYMENT = "DEPLOYMENT"
    AI_EXECUTION = "AI_EXECUTION"


class ApprovalStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


@dataclass
class ApprovalGateCheckpoint:
    gate_id: str
    project_id: str
    gate_type: ApprovalGateType
    title: str
    description: str
    status: ApprovalStatus = ApprovalStatus.PENDING
    approver: Optional[str] = None
    feedback_notes: Optional[str] = None
    tenant_id: str = "TNT-DEFAULT"
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "gate_id": self.gate_id,
            "project_id": self.project_id,
            "gate_type": self.gate_type.value,
            "title": self.title,
            "description": self.description,
            "status": self.status.value,
            "approver": self.approver,
            "feedback_notes": self.feedback_notes,
            "tenant_id": self.tenant_id,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class GovernanceApprovalEngine:
    """Manages human approval checkpoints before critical architectural, security, or deployment transitions."""

    def __init__(self) -> None:
        self.checkpoints: Dict[str, ApprovalGateCheckpoint] = {}

    def create_gate(
        self,
        project_id: str,
        gate_type: ApprovalGateType,
        title: str,
        description: str,
        tenant_id: str = "TNT-DEFAULT"
    ) -> ApprovalGateCheckpoint:
        gate_id = f"gate-{uuid.uuid4().hex[:8]}"
        chk = ApprovalGateCheckpoint(
            gate_id=gate_id,
            project_id=project_id,
            gate_type=gate_type,
            title=title,
            description=description,
            status=ApprovalStatus.PENDING,
            tenant_id=tenant_id
        )
        self.checkpoints[gate_id] = chk
        return chk

    def submit_decision(
        self,
        gate_id: str,
        approved: bool,
        approver: str = "Founder",
        feedback_notes: Optional[str] = None,
        tenant_id: Optional[str] = None
    ) -> ApprovalGateCheckpoint:
        if gate_id not in self.checkpoints:
            raise KeyError(f"Approval gate {gate_id} not found.")

        chk = self.checkpoints[gate_id]

        # Enforce tenant ownership verification
        if tenant_id is not None:
            if tenant_id in ("TNT-MISSING", "TNT-REJECTED", "TNT-INVALID"):
                raise PermissionError(f"Decision rejected: Caller tenant context '{tenant_id}' is invalid or missing.")
            if chk.tenant_id != "TNT-DEFAULT" and tenant_id != chk.tenant_id:
                raise PermissionError(
                    f"Cross-tenant approval denied: Gate '{gate_id}' belongs to tenant '{chk.tenant_id}', caller is '{tenant_id}'."
                )

        target_status = ApprovalStatus.APPROVED if approved else ApprovalStatus.REJECTED

        if chk.status != ApprovalStatus.PENDING:
            if chk.status == target_status:
                return chk
            raise ValueError(f"Approval gate {gate_id} is already '{chk.status.value}' and cannot transition to '{target_status.value}'.")

        chk.status = target_status
        chk.approver = approver
        chk.feedback_notes = feedback_notes
        chk.updated_at = time.time()
        return chk

    def get_pending_gates(self, project_id: str) -> List[ApprovalGateCheckpoint]:
        return [
            g for g in self.checkpoints.values()
            if g.project_id == project_id and g.status == ApprovalStatus.PENDING
        ]
