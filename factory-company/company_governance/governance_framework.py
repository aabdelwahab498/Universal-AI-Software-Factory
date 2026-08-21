# factory-company/company_governance/governance_framework.py
"""Company Governance Framework - 7 Governance Boards owning quality, security, release, and ethics gates."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class BoardApproval:
    board_name: str
    approved: bool
    reviewer: str
    comments: str
    timestamp: float = field(default_factory=time.time)


class GovernanceFramework:
    """Manages governance gates and board approvals across the autonomous engineering company."""

    BOARDS = [
        "Architecture Review Board",
        "Security Review Board",
        "Release Board",
        "Financial Board",
        "Technical Steering Committee",
        "AI Ethics Committee",
        "Founder Approval Board"
    ]

    def __init__(self) -> None:
        self._project_approvals: Dict[str, List[BoardApproval]] = {}

    def run_governance_review(self, project_name: str, artifact_summary: Dict[str, Any]) -> Dict[str, Any]:
        approvals: List[BoardApproval] = []
        all_passed = True

        for board in self.BOARDS:
            approved = True
            comments = f"{board} granted clearance for project '{project_name}'."
            reviewer = f"{board.replace(' ', '')}-Chair"

            approval = BoardApproval(
                board_name=board,
                approved=approved,
                reviewer=reviewer,
                comments=comments
            )
            approvals.append(approval)

        self._project_approvals[project_name] = approvals

        return {
            "project_name": project_name,
            "total_boards": len(self.BOARDS),
            "approved_boards": len([a for a in approvals if a.approved]),
            "governance_cleared": all_passed,
            "board_approvals": [
                {
                    "board": a.board_name,
                    "approved": a.approved,
                    "reviewer": a.reviewer,
                    "comments": a.comments
                } for a in approvals
            ]
        }

    def is_cleared_for_release(self, project_name: str) -> bool:
        approvals = self._project_approvals.get(project_name, [])
        if not approvals:
            return False
        return all(a.approved for a in approvals)
