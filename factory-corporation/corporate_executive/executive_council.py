# factory-corporation/corporate_executive/executive_council.py
"""Corporate Executive Council - 12 Permanent Strategic C-Suite Executive Runtimes."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class ExecutiveCouncilMember:
    title: str
    runtime_id: str
    focus_domain: str
    voting_weight: float = 1.0
    strategic_okrs: List[str] = field(default_factory=list)


class CorporateExecutiveCouncil:
    """Permanent C-Level Executive Council owning long-term corporate objectives and governance."""

    def __init__(self) -> None:
        self.executives: Dict[str, ExecutiveCouncilMember] = {
            "CEO": ExecutiveCouncilMember("Chief Executive Officer", "exec-ceo", "Corporate Growth, Strategic Alignment & Vision", 2.5, ["Achieve 10x ARR growth", "Expand multi-company portfolio"]),
            "CTO": ExecutiveCouncilMember("Chief Technology Officer", "exec-cto", "Technology Stack, Architecture & Innovation", 2.0, ["Enforce zero-tech-debt architecture", "Optimize AI compute cost"]),
            "COO": ExecutiveCouncilMember("Chief Operating Officer", "exec-coo", "Operations, Delivery Efficiency & SLA Compliance", 1.8, ["Maintain sub-4-hour delivery SLA", "Zero operational downtime"]),
            "CFO": ExecutiveCouncilMember("Chief Financial Officer", "exec-cfo", "Financial Accounting, Cash Flow & ROI", 2.0, ["Maintain >= 85% gross margins", "Optimize 24-month cash flow"]),
            "CPO": ExecutiveCouncilMember("Chief Product Officer", "exec-cpo", "Product Discovery, Roadmap & User Experience", 1.6, ["Drive high customer NPS", "Accelerate feature discovery"]),
            "CAIO": ExecutiveCouncilMember("Chief AI Officer", "exec-caio", "AI Models, RAG Pipelines & Agent Governance", 1.8, ["Enhance AI confidence score to 98%+", "Promote reusable prompt patterns"]),
            "CSO": ExecutiveCouncilMember("Chief Security Officer", "exec-cso", "Zero Trust Security, Compliance & Penetration Audit", 2.2, ["Zero critical vulnerability SLA", "100% OWASP compliance"]),
            "CLO": ExecutiveCouncilMember("Chief Legal Officer", "exec-clo", "Corporate Compliance, IP Protection & Licensing", 1.5, ["100% open-source license compliance", "IP protection audit"]),
            "CDO": ExecutiveCouncilMember("Chief Data Officer", "exec-cdo", "Corporate Intelligence, Telemetry & Analytics", 1.4, ["Unified Corporate Brain telemetry", "Real-time metrics tracing"]),
            "CMO": ExecutiveCouncilMember("Chief Marketing Officer", "exec-cmo", "Brand Identity, Market Positioning & Lead Gen", 1.3, ["Position as #1 AI Software Factory", "Expand brand reach"]),
            "CRO": ExecutiveCouncilMember("Chief Sales Officer", "exec-cro", "Enterprise Sales, Monetization & Customer MRR", 1.5, ["Maximize Enterprise SaaS MRR", "Optimize conversion funnel"]),
            "CCO": ExecutiveCouncilMember("Chief Customer Officer", "exec-cco", "Customer Success, Retention & Support SLAs", 1.4, ["Sub-15-minute support response SLA", "99%+ retention rate"])
        }
        self._council_minutes: List[Dict[str, Any]] = []

    def evaluate_corporate_strategy(self, company_name: str, strategic_proposal: Dict[str, Any]) -> Dict[str, Any]:
        evaluations: List[Dict[str, Any]] = []
        total_vote = 0.0
        max_possible = 0.0

        for key, exec_mem in self.executives.items():
            approved = True
            notes = f"{exec_mem.title} endorsed proposal for '{company_name}' within domain: {exec_mem.focus_domain}."

            if key == "CFO" and strategic_proposal.get("budget_cap_usd", 0) > 50000.0:
                approved = False
                notes = "Budget proposal exceeds CFO single-initiative threshold."

            vote = exec_mem.voting_weight if approved else 0.0
            total_vote += vote
            max_possible += exec_mem.voting_weight

            evaluations.append({
                "title": exec_mem.title,
                "approved": approved,
                "weight": exec_mem.voting_weight,
                "notes": notes,
                "okrs": exec_mem.strategic_okrs
            })

        consensus_ratio = total_vote / max_possible
        council_cleared = consensus_ratio >= 0.75

        minutes = {
            "session_id": f"council-{uuid.uuid4().hex[:8]}",
            "company_name": company_name,
            "consensus_cleared": council_cleared,
            "consensus_ratio_percent": round(consensus_ratio * 100, 1),
            "evaluations": evaluations,
            "timestamp": time.time()
        }
        self._council_minutes.append(minutes)
        return minutes

    def get_council_summary(self) -> Dict[str, Any]:
        return {
            "total_csuite_members": len(self.executives),
            "executive_roster": [
                {
                    "title": e.title,
                    "domain": e.focus_domain,
                    "voting_weight": e.voting_weight
                } for e in self.executives.values()
            ],
            "total_sessions_held": len(self._council_minutes)
        }
