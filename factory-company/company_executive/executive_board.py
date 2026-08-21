# factory-company/company_executive/executive_board.py
"""Company Executive Board - 9 long-lived C-Suite strategic decision makers."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ExecutiveRole:
    title: str
    name: str
    focus: str
    approval_weight: float = 1.0


class ExecutiveBoard:
    """Executive Board owning company-wide strategy, approvals, and risk management."""

    def __init__(self) -> None:
        self.executives: Dict[str, ExecutiveRole] = {
            "CEO": ExecutiveRole("Chief Executive Officer", "CEO-Agent", "Company Vision, Business Strategy & Alignment", 2.0),
            "CTO": ExecutiveRole("Chief Technology Officer", "CTO-Agent", "Technology Stack, Engineering Excellence & Architecture", 1.8),
            "CPO": ExecutiveRole("Chief Product Officer", "CPO-Agent", "Product Discovery, Roadmap & User Experience", 1.5),
            "ChiefArchitect": ExecutiveRole("Chief Architect", "ChiefArchitect-Agent", "System Architecture, Patterns & DDD", 1.5),
            "CAIO": ExecutiveRole("Chief AI Officer", "CAIO-Agent", "AI Models, RAG Pipelines & Agent Orchestration", 1.4),
            "CSO": ExecutiveRole("Chief Security Officer", "CSO-Agent", "Cybersecurity, Compliance & Zero-Trust", 1.8),
            "CQO": ExecutiveRole("Chief Quality Officer", "CQO-Agent", "Quality Gates, Test Coverage & Code Standards", 1.3),
            "CDO": ExecutiveRole("Chief Delivery Officer", "CDO-Agent", "Sprint Delivery, CI/CD & Cloud Deployment", 1.3),
            "CFO": ExecutiveRole("Chief Financial Officer", "CFO-Agent", "AI Economics, Budget Caps & ROI Optimization", 1.6),
        }
        self._board_decisions: List[Dict[str, Any]] = []

    def evaluate_project_proposal(self, project_name: str, business_vision: str, estimated_budget: float) -> Dict[str, Any]:
        """Runs executive board evaluation across strategic, technical, financial, and security dimensions."""
        evaluations: List[Dict[str, Any]] = []
        total_score = 0.0
        max_possible = 0.0

        for key, exec_role in self.executives.items():
            approved = True
            comments = f"{exec_role.title} approved strategic vision for '{project_name}' under focus area: {exec_role.focus}."

            if key == "CFO" and estimated_budget > 10000.0:
                approved = False
                comments = f"Budget ${estimated_budget} exceeds CFO soft cap limit."

            score = exec_role.approval_weight if approved else 0.0
            total_score += score
            max_possible += exec_role.approval_weight

            evaluations.append({
                "role": exec_role.title,
                "name": exec_role.name,
                "approved": approved,
                "weight": exec_role.approval_weight,
                "comments": comments
            })

        approval_ratio = total_score / max_possible
        board_approved = approval_ratio >= 0.70

        decision_record = {
            "decision_id": f"dec-{uuid.uuid4().hex[:8]}",
            "project_name": project_name,
            "approved": board_approved,
            "approval_ratio": round(approval_ratio * 100, 1),
            "evaluations": evaluations,
            "timestamp": time.time()
        }
        self._board_decisions.append(decision_record)
        return decision_record

    def get_board_summary(self) -> Dict[str, Any]:
        return {
            "total_executives": len(self.executives),
            "board_members": [
                {
                    "title": e.title,
                    "name": e.name,
                    "focus": e.focus
                } for e in self.executives.values()
            ],
            "decisions_evaluated": len(self._board_decisions)
        }
