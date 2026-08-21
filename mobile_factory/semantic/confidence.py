"""
Semantic Confidence System (v1.0.0)
Evaluates confidence scores for architectural pattern detection, layer classification, framework detection, and dependency inference.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional


@dataclass
class ConfidenceScore:
    """Represents a normalized confidence score (0.0 to 1.0) with justifications."""
    score: float  # 0.0 to 1.0
    justification: str = ""
    evidence: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes confidence score to dictionary."""
        return {
            "score": round(self.score, 4),
            "justification": self.justification,
            "evidence": self.evidence
        }


@dataclass
class InferenceResult:
    """Represents an architectural or framework inference result paired with a ConfidenceScore."""
    result: str
    confidence: ConfidenceScore
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes inference result to dictionary."""
        return {
            "result": self.result,
            "confidence": self.confidence.to_dict(),
            "metadata": self.metadata
        }


class ConfidenceEvaluator:
    """Evaluator engine calculating confidence scores for semantic inferences."""

    def evaluate_architecture_confidence(
        self,
        architecture_type: str,
        layer_counts: Dict[str, int],
        total_classes: int
    ) -> ConfidenceScore:
        """Evaluates confidence for an inferred architecture pattern."""
        if total_classes == 0:
            return ConfidenceScore(score=0.0, justification="No classes discovered.")

        evidence: List[str] = []
        base_score = 0.5

        if architecture_type == "CLEAN_ARCHITECTURE":
            has_pres = layer_counts.get("PRESENTATION", 0) > 0
            has_dom = layer_counts.get("DOMAIN", 0) > 0
            has_data = layer_counts.get("DATA", 0) > 0

            if has_pres and has_dom and has_data:
                base_score += 0.45
                evidence.append("All three core Clean Architecture layers present (Presentation, Domain, Data).")
            elif has_dom and (has_pres or has_data):
                base_score += 0.25
                evidence.append("Partial Clean Architecture layer structure detected.")

            just = f"Clean Architecture confidence based on {len(evidence)} layer signals."
            return ConfidenceScore(score=min(1.0, base_score), justification=just, evidence=evidence)

        elif architecture_type == "MVVM":
            has_pres = layer_counts.get("PRESENTATION", 0) > 0
            has_data = layer_counts.get("DATA", 0) > 0
            if has_pres and has_data:
                base_score += 0.35
                evidence.append("Presentation and Data layer separation detected.")
            just = "MVVM architecture confidence evaluated."
            return ConfidenceScore(score=min(1.0, base_score), justification=just, evidence=evidence)

        return ConfidenceScore(score=0.3, justification="Fallback default architecture confidence.")

    def evaluate_framework_confidence(
        self,
        framework_name: str,
        signal_count: int
    ) -> ConfidenceScore:
        """Evaluates confidence score for detected framework signals."""
        if signal_count == 0:
            return ConfidenceScore(score=0.0, justification=f"No signals found for {framework_name}.")

        score = min(1.0, 0.6 + (signal_count * 0.1))
        just = f"Detected {signal_count} annotations/class signals for {framework_name}."
        evidence = [f"{signal_count} matching symbols/annotations"]
        return ConfidenceScore(score=score, justification=just, evidence=evidence)
