"""
Change Planning Engine Facade (v1.0.0)
Converts EngineeringIntelligenceReport and ConsensusDecision objects into comprehensive TransformationPlan instances.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider
from mobile_factory.orchestration.consensus_engine import ConsensusDecision
from mobile_factory.orchestration.report_builder import EngineeringIntelligenceReport
from mobile_factory.planning.models import (
    TransformationPlan, ChangeRequest, ChangeStep, AffectedComponent,
    RiskAssessment, ValidationRequirement, RollbackStrategy
)
from mobile_factory.planning.impact_analyzer import ChangeImpactAnalyzer
from mobile_factory.planning.rule_engine import TransformationRuleEngine
from mobile_factory.planning.risk_evaluator import TransformationRiskEvaluator
from mobile_factory.planning.validation_planner import ValidationPlanner
from mobile_factory.planning.rollback_planner import RollbackPlanner


class ChangePlanningEngine:
    """
    Facade: ChangePlanningEngine

    Responsibilities:
        Converts ConsensusDecision objects or EngineeringIntelligenceReport outputs into structured TransformationPlans.
        Invokes ChangeImpactAnalyzer, TransformationRuleEngine, TransformationRiskEvaluator,
        ValidationPlanner, and RollbackPlanner.
    """

    def __init__(
        self,
        impact_analyzer: Optional[ChangeImpactAnalyzer] = None,
        rule_engine: Optional[TransformationRuleEngine] = None,
        risk_evaluator: Optional[TransformationRiskEvaluator] = None,
        validation_planner: Optional[ValidationPlanner] = None,
        rollback_planner: Optional[RollbackPlanner] = None
    ) -> None:
        self.impact_analyzer = impact_analyzer or ChangeImpactAnalyzer()
        self.rule_engine = rule_engine or TransformationRuleEngine()
        self.risk_evaluator = risk_evaluator or TransformationRiskEvaluator()
        self.validation_planner = validation_planner or ValidationPlanner()
        self.rollback_planner = rollback_planner or RollbackPlanner()

    def create_plan_from_decision(
        self,
        consensus_decision: ConsensusDecision,
        knowledge_provider: SemanticKnowledgeProvider
    ) -> TransformationPlan:
        """Constructs a TransformationPlan from a single ConsensusDecision."""
        request = ChangeRequest(
            decision_id=consensus_decision.decision_id,
            action_kind=consensus_decision.unified_action,
            reasoning=consensus_decision.reasoning,
            priority=consensus_decision.priority
        )

        # 1. Analyze impact
        affected_comps = self.impact_analyzer.analyze_impact(
            knowledge_provider,
            consensus_decision.affected_components
        )

        # 2. Generate ChangeSteps
        steps = self.rule_engine.generate_steps(
            consensus_decision.unified_action,
            affected_comps
        )

        # 3. Evaluate Risk
        risk = self.risk_evaluator.evaluate_risk(
            affected_comps,
            consensus_decision.consensus_confidence
        )

        # 4. Plan Validations
        validations = self.validation_planner.plan_validations(affected_comps)

        # 5. Plan Rollback Strategy
        rollback = self.rollback_planner.plan_rollback(affected_comps)

        return TransformationPlan(
            project_name=knowledge_provider.get_project_name(),
            request=request,
            steps=steps,
            affected_components=affected_comps,
            risk=risk,
            validation_requirements=validations,
            rollback_strategy=rollback,
            confidence=consensus_decision.consensus_confidence
        )

    def create_plans_from_report(
        self,
        report: EngineeringIntelligenceReport,
        knowledge_provider: SemanticKnowledgeProvider
    ) -> List[TransformationPlan]:
        """Constructs a list of TransformationPlans for all consensus decisions in report."""
        plans: List[TransformationPlan] = []
        for dec in report.consensus_decisions:
            plan = self.create_plan_from_decision(dec, knowledge_provider)
            plans.append(plan)
        return plans
