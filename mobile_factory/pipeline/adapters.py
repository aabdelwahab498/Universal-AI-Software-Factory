"""
Pipeline Integration Adapters (v1.0.0)
Decouples agent and engine subsystems from the pipeline orchestrator via adapter wrappers.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.core.context import ExecutionContext
from mobile_factory.models.semantic_models import SemanticProjectModel
from mobile_factory.agents.architect.architect_agent import FlutterArchitectAgent
from mobile_factory.agents.quality.quality_agent import FlutterQualityAgent
from mobile_factory.orchestration import MultiAgentOrchestrator, EngineeringIntelligenceReport, ConsensusDecision
from mobile_factory.planning.planning_engine import ChangePlanningEngine, TransformationPlan
from mobile_factory.generation.generation_engine import DartCodeGenerationEngine, GenerationResult
from mobile_factory.validation.quality_gate import ValidationGate, ValidationGateResult
from mobile_factory.execution.execution_engine import TransformationExecutor, ExecutionResult


class ArchitectAgentAdapter:
    """Adapter wrapping FlutterArchitectAgent evaluation."""

    def __init__(self, agent: Optional[FlutterArchitectAgent] = None) -> None:
        self.agent = agent or FlutterArchitectAgent()

    def evaluate_architecture(self, model: SemanticProjectModel, ctx: ExecutionContext) -> Dict[str, Any]:
        """Runs architect evaluation returning report dict."""
        from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider
        provider = SemanticKnowledgeProvider(model)
        result = self.agent.analyze_architecture(provider)
        return result.to_dict()


class QualityAgentAdapter:
    """Adapter wrapping FlutterQualityAgent evaluation."""

    def __init__(self, agent: Optional[FlutterQualityAgent] = None) -> None:
        self.agent = agent or FlutterQualityAgent()

    def evaluate_quality(self, model: SemanticProjectModel, ctx: ExecutionContext) -> Dict[str, Any]:
        """Runs quality evaluation returning report dict."""
        from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider
        provider = SemanticKnowledgeProvider(model)
        result = self.agent.analyze_quality(provider)
        return result.to_dict()


class ConsensusAdapter:
    """Adapter wrapping MultiAgentOrchestrator consensus generation."""

    def __init__(self, orchestrator: Optional[MultiAgentOrchestrator] = None) -> None:
        self.orchestration = orchestrator or MultiAgentOrchestrator()

    def generate_consensus(self, workspace_root: Path, ctx: ExecutionContext) -> EngineeringIntelligenceReport:
        """Executes multi-agent consensus evaluation."""
        return self.orchestration.run_multi_agent_analysis(workspace_root, ctx)


class PlanningAdapter:
    """Adapter wrapping ChangePlanningEngine transformation planning."""

    def __init__(self, engine: Optional[ChangePlanningEngine] = None) -> None:
        self.engine = engine or ChangePlanningEngine()

    def create_plan(
        self,
        decision: ConsensusDecision,
        model: SemanticProjectModel
    ) -> TransformationPlan:
        """Creates a TransformationPlan from ConsensusDecision."""
        from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider
        provider = SemanticKnowledgeProvider(model)
        return self.engine.create_plan_from_decision(decision, provider)


class GenerationAdapter:
    """Adapter wrapping DartCodeGenerationEngine AST code generation."""

    def __init__(self, engine: Optional[DartCodeGenerationEngine] = None) -> None:
        self.engine = engine or DartCodeGenerationEngine()

    def generate_code(
        self,
        plan: TransformationPlan,
        model: SemanticProjectModel,
        workspace_root: Optional[Path] = None,
        dry_run: bool = True
    ) -> GenerationResult:
        """Generates AST code for plan."""
        return self.engine.generate_code_for_plan(plan, model, workspace_root=workspace_root, dry_run=dry_run)


class ValidationAdapter:
    """Adapter wrapping ValidationGate quality evaluation."""

    def __init__(self, gate: Optional[ValidationGate] = None) -> None:
        self.gate = gate or ValidationGate()

    def evaluate_validation(
        self,
        generated_result: GenerationResult,
        before_model: SemanticProjectModel,
        after_model: SemanticProjectModel,
        workspace_root: Optional[Path] = None
    ) -> ValidationGateResult:
        """Evaluates Quality Gate validation across generated files."""
        return self.gate.evaluate_gate(
            generated_result.generated_files,
            before_model,
            after_model,
            workspace_root=workspace_root
        )


class ExecutionAdapter:
    """Adapter wrapping TransformationExecutor safe execution."""

    def __init__(self, executor: Optional[TransformationExecutor] = None) -> None:
        self.executor = executor or TransformationExecutor()

    def execute_transformation(
        self,
        plan: TransformationPlan,
        model: SemanticProjectModel,
        workspace_root: Path,
        ctx: ExecutionContext
    ) -> ExecutionResult:
        """Executes safe transformation plan with atomic writes and automatic rollback capability."""
        return self.executor.execute_plan(plan, model, workspace_root=workspace_root, context=ctx)
