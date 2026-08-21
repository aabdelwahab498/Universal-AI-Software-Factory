"""
Decision Framework Infrastructure (v1.0.0)
Defines structured decision models, results, contexts, and evaluation rules for AI Agent reasoning outputs.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from mobile_factory.core.exceptions import MobileFactoryError


@dataclass
class Decision:
    """Represents a structured reasoning decision produced by an AI agent."""
    action: str
    reasoning: str
    confidence: float = 1.0  # 0.0 to 1.0
    affected_components: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes decision to dictionary."""
        return {
            "action": self.action,
            "reasoning": self.reasoning,
            "confidence": round(self.confidence, 4),
            "affected_components": self.affected_components,
            "metadata": self.metadata
        }


@dataclass
class DecisionResult:
    """Represents the execution outcome of an agent decision."""
    decision: Decision
    status: str  # EXECUTED, BLOCKED, REJECTED
    outputs: Dict[str, Any] = field(default_factory=dict)
    execution_time_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Serializes decision result to dictionary."""
        return {
            "decision": self.decision.to_dict(),
            "status": self.status,
            "outputs": self.outputs,
            "execution_time_ms": self.execution_time_ms
        }


@dataclass
class DecisionContext:
    """Represents reasoning context and constraints supplied during decision evaluation."""
    task_goal: str
    available_actions: List[str] = field(default_factory=list)
    constraint_rules: List[str] = field(default_factory=list)
    minimum_confidence_threshold: float = 0.70

    def to_dict(self) -> Dict[str, Any]:
        """Serializes decision context to dictionary."""
        return {
            "task_goal": self.task_goal,
            "available_actions": self.available_actions,
            "constraint_rules": self.constraint_rules,
            "minimum_confidence_threshold": self.minimum_confidence_threshold
        }


class DecisionEvaluator:
    """Evaluates whether an agent Decision satisfies context constraints and confidence thresholds."""

    def evaluate(self, decision: Decision, context: DecisionContext) -> DecisionResult:
        """Evaluates decision against context constraints and confidence thresholds."""
        if decision.confidence < context.minimum_confidence_threshold:
            return DecisionResult(
                decision=decision,
                status="REJECTED",
                outputs={"reason": f"Confidence {decision.confidence:.2f} below required threshold {context.minimum_confidence_threshold:.2f}."}
            )

        if context.available_actions and decision.action not in context.available_actions:
            return DecisionResult(
                decision=decision,
                status="BLOCKED",
                outputs={"reason": f"Action '{decision.action}' is not in allowed actions list."}
            )

        return DecisionResult(
            decision=decision,
            status="EXECUTED",
            outputs={"valid": True}
        )
