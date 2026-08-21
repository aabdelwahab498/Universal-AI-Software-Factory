"""
Flutter Architect Intelligence Agent Implementation (v1.0.0)
Specialized AI Agent providing architectural pattern detection, layer boundary evaluation, and refactoring decisions.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.contracts.agent_contract import IMobileAgent
from mobile_factory.core.context import ExecutionContext
from mobile_factory.agents.context import AgentContext
from mobile_factory.agents.decision import Decision, DecisionContext, DecisionEvaluator, DecisionResult
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider
from mobile_factory.agents.architect.models import (
    ArchitectureAnalysisRequest, ArchitectureAnalysisResult, ArchitectureFinding,
    ArchitectureRecommendation, ArchitectureReport
)
from mobile_factory.agents.architect.rule_engine import ArchitectureRuleEngine


class FlutterArchitectAgent(IMobileAgent):
    """
    Agent: FlutterArchitectAgent

    Responsibilities:
        Analyzes Flutter codebase architecture via SemanticKnowledgeProvider.
        Evaluates Clean Architecture, MVVM, and Feature-Based pattern compliance.
        Runs ArchitectureRuleEngine to identify boundary violations and generates DecisionResults.
    """

    def __init__(
        self,
        rule_engine: Optional[ArchitectureRuleEngine] = None,
        evaluator: Optional[DecisionEvaluator] = None
    ) -> None:
        self.rule_engine = rule_engine or ArchitectureRuleEngine()
        self.evaluator = evaluator or DecisionEvaluator()

    @property
    def agent_id(self) -> str:
        return "flutter_architect_agent"

    @property
    def name(self) -> str:
        return "Flutter Architect Intelligence Agent"

    @property
    def role_description(self) -> str:
        return "Analyzes Flutter application architectures, evaluates layer boundaries, detects Clean Architecture/MVVM patterns, and produces architectural recommendations."

    @property
    def capabilities(self) -> List[str]:
        return ["ANALYZE_ARCHITECTURE", "EVALUATE_RULES", "RECOMMEND_PATTERNS"]

    def execute_task(self, task_input: Dict[str, Any], context: ExecutionContext) -> Dict[str, Any]:
        """
        Executes architecture analysis tasks. Note: When invoked via AgentRuntime,
        task_input contains parameters and project_context.
        """
        action = task_input.get("action", "ANALYZE_ARCHITECTURE")
        params = task_input.get("parameters", {})

        # Knowledge provider can be passed directly in task_input parameters or through AgentContext
        knowledge_provider: Optional[SemanticKnowledgeProvider] = params.get("knowledge_provider")
        if not knowledge_provider:
            # Fallback mock/empty provider if none supplied
            from mobile_factory.models import SemanticProjectModel
            knowledge_provider = SemanticKnowledgeProvider(SemanticProjectModel(project_name="unnamed"))

        # Run analysis
        result = self.analyze_architecture(knowledge_provider)

        # Generate structured DecisionResult
        decision = self.create_decision(result)
        decision_context = DecisionContext(
            task_goal=f"Architecture Analysis ({action})",
            minimum_confidence_threshold=0.70
        )
        evaluated_decision = self.evaluator.evaluate(decision, decision_context)

        return {
            "action": action,
            "architecture_type": result.architecture_type,
            "confidence": result.confidence,
            "findings": [f.to_dict() for f in result.findings],
            "recommendations": [r.to_dict() for r in result.recommendations],
            "decision": decision.to_dict(),
            "decision_status": evaluated_decision.status,
            "summary": f"Analyzed {knowledge_provider.get_project_name()}: Pattern {result.architecture_type} (Confidence: {result.confidence:.2f})"
        }

    def analyze_architecture(
        self,
        knowledge_provider: SemanticKnowledgeProvider
    ) -> ArchitectureAnalysisResult:
        """Analyzes project architecture via SemanticKnowledgeProvider."""
        conf_score = knowledge_provider.get_architecture_confidence()
        suggested_arch = knowledge_provider.model.architecture_graph.suggested_architecture

        # Calculate layer distribution
        nodes = knowledge_provider.model.architecture_graph.nodes.values()
        layer_dist: Dict[str, int] = {}
        for n in nodes:
            layer_dist[n.layer] = layer_dist.get(n.layer, 0) + 1

        # Run rule engine
        findings = self.rule_engine.evaluate_rules(knowledge_provider)
        recommendations = self.rule_engine.generate_recommendations(findings)

        return ArchitectureAnalysisResult(
            architecture_type=suggested_arch,
            confidence=conf_score.score,
            findings=findings,
            recommendations=recommendations,
            layer_distribution=layer_dist
        )

    def create_decision(self, result: ArchitectureAnalysisResult) -> Decision:
        """Converts ArchitectureAnalysisResult into a structured Decision object."""
        if any(f.severity == "ERROR" for f in result.findings):
            action = "REFACTOR_DEPENDENCY_DIRECTION"
            reasoning = "Discovered architectural boundary violations (e.g. Domain depending on Presentation)."
        elif any(f.severity == "WARNING" for f in result.findings):
            action = "DECOUPLE_DATA_IMPLEMENTATIONS"
            reasoning = "Discovered direct dependencies from Presentation to Data implementations."
        else:
            action = "MAINTAIN_ARCHITECTURE"
            reasoning = f"Architecture adheres cleanly to {result.architecture_type} standards."

        affected: List[str] = []
        for f in result.findings:
            affected.extend(f.affected_components)

        return Decision(
            action=action,
            reasoning=reasoning,
            confidence=result.confidence,
            affected_components=sorted(list(set(affected)))
        )
