"""
Multi-Agent Consensus Engine (v1.0.0)
Compares agent decisions, resolves conflicts, evaluates combined confidence, and produces ConsensusDecision objects.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from mobile_factory.orchestration.aggregator import UnifiedAnalysisResult
from mobile_factory.orchestration.priority_evaluator import PriorityEvaluator


@dataclass
class ConsensusDecision:
    """Represents a unified consensus engineering decision produced by collaborating agents."""
    unified_action: str
    reasoning: str
    consensus_confidence: float  # 0.0 to 1.0
    priority: str  # CRITICAL, HIGH, MEDIUM, LOW
    agreement_status: str  # AGREEMENT, CONFLICT_RESOLVED, SINGLE_AGENT
    contributing_agents: List[str] = field(default_factory=list)
    affected_components: List[str] = field(default_factory=list)
    decision_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> Dict[str, Any]:
        """Serializes consensus decision to dictionary."""
        return {
            "decision_id": self.decision_id,
            "unified_action": self.unified_action,
            "reasoning": self.reasoning,
            "consensus_confidence": round(self.consensus_confidence, 4),
            "priority": self.priority,
            "agreement_status": self.agreement_status,
            "contributing_agents": self.contributing_agents,
            "affected_components": self.affected_components
        }


class ConsensusEngine:
    """Consensus Engine comparing decisions across FlutterArchitectAgent and FlutterQualityAgent."""

    def __init__(self, priority_evaluator: Optional[PriorityEvaluator] = None) -> None:
        self.priority_evaluator = priority_evaluator or PriorityEvaluator()

    def evaluate_consensus(self, unified_result: UnifiedAnalysisResult) -> List[ConsensusDecision]:
        """Analyzes decisions from all agents in unified_result and resolves consensus decisions."""
        consensus_decisions: List[ConsensusDecision] = []

        arch_res = unified_result.architecture_result
        qual_res = unified_result.quality_result

        arch_decision = arch_res.get("decision", {}) if arch_res else {}
        qual_decision = qual_res.get("decision", {}) if qual_res else {}

        arch_action = arch_decision.get("action")
        qual_action = qual_decision.get("action")

        # Scenario 1: Both agents present
        if arch_action and qual_action:
            if arch_action == qual_action or "MAINTAIN" in arch_action and "MAINTAIN" in qual_action:
                # Direct Agreement
                avg_conf = (arch_decision.get("confidence", 1.0) + qual_decision.get("confidence", 1.0)) / 2.0
                combined_components = sorted(list(set(arch_decision.get("affected_components", []) + qual_decision.get("affected_components", []))))
                consensus_decisions.append(ConsensusDecision(
                    unified_action=arch_action,
                    reasoning=f"Both Flutter Architect and Quality agents agree on action: {arch_decision.get('reasoning')}",
                    consensus_confidence=avg_conf,
                    priority="MEDIUM" if "MAINTAIN" in arch_action else "HIGH",
                    agreement_status="AGREEMENT",
                    contributing_agents=["flutter_architect_agent", "flutter_quality_agent"],
                    affected_components=combined_components
                ))

            else:
                # Conflict Resolution: Determine higher priority action (Architect boundary errors > Quality class sizes)
                if arch_action in ["REFACTOR_DEPENDENCY_DIRECTION", "DECOUPLE_DATA_IMPLEMENTATIONS"]:
                    action = arch_action
                    reason = f"Conflict resolved in favor of Architecture Agent boundary rule: {arch_decision.get('reasoning')}"
                    conf = arch_decision.get("confidence", 0.90)
                    prio = "HIGH"
                else:
                    action = qual_action
                    reason = f"Conflict resolved in favor of Quality Agent defect finding: {qual_decision.get('reasoning')}"
                    conf = qual_decision.get("confidence", 0.85)
                    prio = "HIGH"

                combined_components = sorted(list(set(arch_decision.get("affected_components", []) + qual_decision.get("affected_components", []))))
                consensus_decisions.append(ConsensusDecision(
                    unified_action=action,
                    reasoning=reason,
                    consensus_confidence=conf,
                    priority=prio,
                    agreement_status="CONFLICT_RESOLVED",
                    contributing_agents=["flutter_architect_agent", "flutter_quality_agent"],
                    affected_components=combined_components
                ))

        # Scenario 2: Single agent results
        elif arch_action:
            consensus_decisions.append(ConsensusDecision(
                unified_action=arch_action,
                reasoning=arch_decision.get("reasoning", ""),
                consensus_confidence=arch_decision.get("confidence", 0.90),
                priority="HIGH" if "REFACTOR" in arch_action else "MEDIUM",
                agreement_status="SINGLE_AGENT",
                contributing_agents=["flutter_architect_agent"],
                affected_components=arch_decision.get("affected_components", [])
            ))

        elif qual_action:
            consensus_decisions.append(ConsensusDecision(
                unified_action=qual_action,
                reasoning=qual_decision.get("reasoning", ""),
                consensus_confidence=qual_decision.get("confidence", 0.85),
                priority="HIGH" if "IMPROVE" in qual_action else "MEDIUM",
                agreement_status="SINGLE_AGENT",
                contributing_agents=["flutter_quality_agent"],
                affected_components=qual_decision.get("affected_components", [])
            ))

        return consensus_decisions
