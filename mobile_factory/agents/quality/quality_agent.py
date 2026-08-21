"""
Flutter Quality Intelligence Agent Implementation (v1.0.0)
Specialized AI Agent evaluating code quality, computing maintainability scores, detecting defects, and generating refactoring decisions.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.contracts.agent_contract import IMobileAgent
from mobile_factory.core.context import ExecutionContext
from mobile_factory.agents.decision import Decision, DecisionContext, DecisionEvaluator
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider
from mobile_factory.agents.quality.models import (
    QualityAnalysisRequest, QualityAnalysisResult, QualityFinding,
    QualityRecommendation, QualityReport, QualityScore
)
from mobile_factory.agents.quality.rule_engine import QualityRuleEngine
from mobile_factory.agents.quality.best_practice_analyzer import FlutterBestPracticeAnalyzer
from mobile_factory.agents.quality.scoring_calculator import QualityScoreCalculator


class FlutterQualityAgent(IMobileAgent):
    """
    Agent: FlutterQualityAgent

    Responsibilities:
        Evaluates Flutter codebase quality via SemanticKnowledgeProvider.
        Calculates architecture, maintainability, dependency health, and practice scores.
        Runs QualityRuleEngine and FlutterBestPracticeAnalyzer to detect defects.
        Generates structured Decision objects.
    """

    def __init__(
        self,
        rule_engine: Optional[QualityRuleEngine] = None,
        best_practice_analyzer: Optional[FlutterBestPracticeAnalyzer] = None,
        scoring_calculator: Optional[QualityScoreCalculator] = None,
        evaluator: Optional[DecisionEvaluator] = None
    ) -> None:
        self.rule_engine = rule_engine or QualityRuleEngine()
        self.best_practice_analyzer = best_practice_analyzer or FlutterBestPracticeAnalyzer()
        self.scoring_calculator = scoring_calculator or QualityScoreCalculator()
        self.evaluator = evaluator or DecisionEvaluator()

    @property
    def agent_id(self) -> str:
        return "flutter_quality_agent"

    @property
    def name(self) -> str:
        return "Flutter Quality Intelligence Agent"

    @property
    def role_description(self) -> str:
        return "Evaluates Flutter code quality, computes maintainability and architecture scores, detects quality defects, and generates refactoring recommendations."

    @property
    def capabilities(self) -> List[str]:
        return ["EVALUATE_QUALITY", "SCORE_CODEBASE", "RECOMMEND_REFACTORING"]

    def execute_task(self, task_input: Dict[str, Any], context: ExecutionContext) -> Dict[str, Any]:
        """Executes quality evaluation task and returns structured result payload."""
        action = task_input.get("action", "EVALUATE_QUALITY")
        params = task_input.get("parameters", {})

        knowledge_provider: Optional[SemanticKnowledgeProvider] = params.get("knowledge_provider")
        if not knowledge_provider:
            from mobile_factory.models import SemanticProjectModel
            knowledge_provider = SemanticKnowledgeProvider(SemanticProjectModel(project_name="unnamed"))

        result = self.analyze_quality(knowledge_provider)
        decision = self.create_decision(result)
        decision_context = DecisionContext(
            task_goal=f"Quality Analysis ({action})",
            minimum_confidence_threshold=0.70
        )
        evaluated_decision = self.evaluator.evaluate(decision, decision_context)

        return {
            "action": action,
            "overall_score": result.scores.overall_score,
            "scores": result.scores.to_dict(),
            "findings": [f.to_dict() for f in result.findings],
            "recommendations": [r.to_dict() for r in result.recommendations],
            "decision": decision.to_dict(),
            "decision_status": evaluated_decision.status,
            "summary": f"Quality Analysis for {knowledge_provider.get_project_name()}: Overall Score {result.scores.overall_score:.2f} ({len(result.findings)} findings)"
        }

    def analyze_quality(
        self,
        knowledge_provider: SemanticKnowledgeProvider
    ) -> QualityAnalysisResult:
        """Analyzes quality via SemanticKnowledgeProvider."""
        rule_findings = self.rule_engine.evaluate_rules(knowledge_provider)
        practice_findings = self.best_practice_analyzer.analyze_flutter_practices(knowledge_provider)
        all_findings = rule_findings + practice_findings

        rule_recs = self.rule_engine.generate_recommendations(rule_findings)
        scores = self.scoring_calculator.calculate_scores(knowledge_provider, rule_findings, practice_findings)

        metrics = {
            "total_classes": len(knowledge_provider.get_classes()),
            "framework_signals": knowledge_provider.get_framework_signals()
        }

        return QualityAnalysisResult(
            scores=scores,
            findings=all_findings,
            recommendations=rule_recs,
            metrics=metrics
        )

    def create_decision(self, result: QualityAnalysisResult) -> Decision:
        """Converts QualityAnalysisResult into a structured Decision object."""
        large_class_findings = [f for f in result.findings if f.rule_id == "LARGE_CLASS"]
        circular_findings = [f for f in result.findings if f.rule_id == "CIRCULAR_DEPENDENCY"]

        if large_class_findings:
            target_cls = large_class_findings[0].affected_components[0] if large_class_findings[0].affected_components else "Class"
            action = "IMPROVE_CLASS_RESPONSIBILITY"
            reasoning = f"Component '{target_cls}' contains excessive responsibilities and fields."
            confidence = 0.89
        elif circular_findings:
            action = "RESOLVE_CIRCULAR_DEPENDENCIES"
            reasoning = "Discovered circular dependency cycles degrading codebase maintainability."
            confidence = 0.92
        elif result.scores.overall_score >= 0.85:
            action = "MAINTAIN_QUALITY_STANDARDS"
            reasoning = f"Codebase satisfies high quality threshold (Score: {result.scores.overall_score:.2f})."
            confidence = 0.95
        else:
            action = "REFACTOR_CODEBASE_QUALITY"
            reasoning = f"Codebase quality score ({result.scores.overall_score:.2f}) requires structural refactoring."
            confidence = 0.85

        affected: List[str] = []
        for f in result.findings:
            affected.extend(f.affected_components)

        return Decision(
            action=action,
            reasoning=reasoning,
            confidence=confidence,
            affected_components=sorted(list(set(affected)))
        )
