"""
Mobile Factory Pipeline Orchestrator Facade (v1.0.0)
Coordinates the complete end-to-end Mobile Factory intelligence pipeline across 13 distinct stages.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.core.context import ExecutionContext
from mobile_factory.analyzers import ProjectDiscoveryService, DartSemanticAnalyzer
from mobile_factory.benchmarking.pipeline_adapter import BenchmarkingAdapter
from mobile_factory.pipeline.models import (
    PipelineState, PipelineExecutionContext, FactoryExecutionReport
)
from mobile_factory.pipeline.adapters import (
    ArchitectAgentAdapter, QualityAgentAdapter, ConsensusAdapter,
    PlanningAdapter, GenerationAdapter, ValidationAdapter, ExecutionAdapter
)


class MobileFactoryPipelineOrchestrator:
    """
    Facade: MobileFactoryPipelineOrchestrator

    Stages:
        1. DISCOVERY                - Scans manifest and layout directory structure.
        2. PROJECT PROFILING        - Computes file metrics LOC and complexity.
        3. ARCHITECTURE FINGERPRINT - Detects Clean, MVVM, BLoC, Feature-First, Legacy patterns.
        4. QUALITY BENCHMARK        - Computes 5 quantitative quality metrics.
        5. HARDENING GATE           - Evaluates readiness (READY, WARNING, BLOCKED).
        6. ANALYSIS                 - Parses Dart source into AST & builds SemanticProjectModel.
        7. INTELLIGENCE            - Evaluates Architect and Quality agent rules.
        8. DECISION                 - Synthesizes consensus decision via MultiAgentOrchestrator.
        9. PLANNING                 - Constructs TransformationPlan with steps & impact analysis.
        10. GENERATION              - Emits programmatically controlled Dart 3.x AST code.
        11. VALIDATION              - Evaluates ValidationGate (compilation & architecture check).
        12. EXECUTION               - Executes safe atomic mutations under snapshot protection.
        13. DELIVERY                - Emits unified FactoryExecutionReport & Delivery Package.
    """

    def __init__(
        self,
        discovery_service: Optional[ProjectDiscoveryService] = None,
        benchmarking_adapter: Optional[BenchmarkingAdapter] = None,
        semantic_analyzer: Optional[DartSemanticAnalyzer] = None,
        architect_adapter: Optional[ArchitectAgentAdapter] = None,
        quality_adapter: Optional[QualityAgentAdapter] = None,
        consensus_adapter: Optional[ConsensusAdapter] = None,
        planning_adapter: Optional[PlanningAdapter] = None,
        generation_adapter: Optional[GenerationAdapter] = None,
        validation_adapter: Optional[ValidationAdapter] = None,
        execution_adapter: Optional[ExecutionAdapter] = None
    ) -> None:
        self.discovery_service = discovery_service or ProjectDiscoveryService()
        self.benchmarking_adapter = benchmarking_adapter or BenchmarkingAdapter()
        self.semantic_analyzer = semantic_analyzer or DartSemanticAnalyzer()
        self.architect_adapter = architect_adapter or ArchitectAgentAdapter()
        self.quality_adapter = quality_adapter or QualityAgentAdapter()
        self.consensus_adapter = consensus_adapter or ConsensusAdapter()
        self.planning_adapter = planning_adapter or PlanningAdapter()
        self.generation_adapter = generation_adapter or GenerationAdapter()
        self.validation_adapter = validation_adapter or ValidationAdapter()
        self.execution_adapter = execution_adapter or ExecutionAdapter()

    def run_pipeline(
        self,
        workspace_root: Path,
        context: Optional[ExecutionContext] = None
    ) -> FactoryExecutionReport:
        """
        Executes the complete Mobile Factory pipeline end-to-end.

        Args:
            workspace_root: Path to Flutter project directory.
            context: ExecutionContext instance.

        Returns:
            FactoryExecutionReport detailing execution status, detected issues, applied transformations, and delivery package.
        """
        ctx = context or ExecutionContext()
        pctx = PipelineExecutionContext(
            project_name=workspace_root.name,
            workspace_root=workspace_root
        )

        try:
            # Stage 1: DISCOVERY
            pctx.state = PipelineState.DISCOVERING
            pctx.profile = self.discovery_service.analyze_project(workspace_root, ctx)

            # Stage 2-5: BENCHMARKING & HARDENING GATING (Sprint 5.2)
            pctx.state = PipelineState.BENCHMARKING
            bench_data = self.benchmarking_adapter.run_benchmark(workspace_root)
            pctx.benchmark_report = bench_data["benchmark"]
            pctx.hardening_result = bench_data["hardening"]

            if pctx.hardening_result.get("status") == "BLOCKED":
                pctx.state = PipelineState.FAILED
                return FactoryExecutionReport(
                    project_name=pctx.project_name,
                    pipeline_status="FAILED",
                    confidence_score=0.0,
                    detected_issues=[{"hardening_gating": pctx.hardening_result}],
                    decisions_generated=[],
                    transformations_applied=[],
                    validation_status="BLOCKED_ON_HARDENING",
                    delivery_status="BLOCKED"
                )

            # Stage 6: ANALYSIS
            pctx.state = PipelineState.ANALYZING
            pctx.semantic_model = self.semantic_analyzer.analyze_semantic_project(workspace_root, ctx)

            # Stage 7: INTELLIGENCE
            pctx.state = PipelineState.EVALUATING
            pctx.architect_report = self.architect_adapter.evaluate_architecture(pctx.semantic_model, ctx)
            pctx.quality_report = self.quality_adapter.evaluate_quality(pctx.semantic_model, ctx)

            # Stage 8: DECISION
            consensus_report = self.consensus_adapter.generate_consensus(workspace_root, ctx)
            pctx.consensus_report = consensus_report.to_dict()

            decisions = consensus_report.consensus_decisions
            if not decisions:
                pctx.state = PipelineState.COMPLETED
                return FactoryExecutionReport(
                    project_name=pctx.project_name,
                    pipeline_status="COMPLETED",
                    confidence_score=1.0,
                    detected_issues=consensus_report.conflicting_opinions,
                    decisions_generated=[],
                    transformations_applied=[],
                    validation_status="NO_CHANGES_REQUIRED",
                    delivery_status="CLEAN_PROJECT"
                )

            primary_decision = decisions[0]

            # Stage 9: PLANNING
            pctx.state = PipelineState.PLANNING
            pctx.transformation_plan = self.planning_adapter.create_plan(primary_decision, pctx.semantic_model)

            # Stage 10: GENERATION
            pctx.state = PipelineState.GENERATING
            pctx.generation_result = self.generation_adapter.generate_code(
                pctx.transformation_plan,
                pctx.semantic_model,
                workspace_root=None,
                dry_run=True
            )

            # Stage 11: VALIDATION (Pre-Execution Validation)
            pctx.state = PipelineState.VALIDATING
            pctx.validation_result = self.validation_adapter.evaluate_validation(
                pctx.generation_result,
                pctx.semantic_model,
                pctx.semantic_model,
                workspace_root=workspace_root
            )

            if not pctx.validation_result.gate_passed:
                pctx.state = PipelineState.FAILED
                return FactoryExecutionReport(
                    project_name=pctx.project_name,
                    pipeline_status="FAILED",
                    confidence_score=pctx.transformation_plan.confidence,
                    detected_issues=consensus_report.conflicting_opinions,
                    decisions_generated=[primary_decision.to_dict()],
                    transformations_applied=[],
                    validation_status="BLOCKED",
                    delivery_status="BLOCKED"
                )

            # Stage 12: EXECUTION (Safe Atomic Writes & Commit / Rollback)
            pctx.state = PipelineState.EXECUTING
            pctx.execution_result = self.execution_adapter.execute_transformation(
                pctx.transformation_plan,
                pctx.semantic_model,
                workspace_root=workspace_root,
                ctx=ctx
            )

            # Stage 13: DELIVERY
            if pctx.execution_result.status == "COMMITTED":
                pctx.state = PipelineState.COMPLETED
                applied_files = pctx.execution_result.delivery_package.get("applied_files", [])

                return FactoryExecutionReport(
                    project_name=pctx.project_name,
                    pipeline_status="COMPLETED",
                    confidence_score=pctx.transformation_plan.confidence,
                    detected_issues=consensus_report.conflicting_opinions,
                    decisions_generated=[primary_decision.to_dict()],
                    transformations_applied=applied_files,
                    validation_status="PASSED",
                    delivery_status="READY_FOR_COMMITTING",
                    delivery_package=pctx.execution_result.delivery_package
                )
            else:
                pctx.state = PipelineState.ROLLED_BACK
                return FactoryExecutionReport(
                    project_name=pctx.project_name,
                    pipeline_status="ROLLED_BACK",
                    confidence_score=pctx.transformation_plan.confidence,
                    detected_issues=consensus_report.conflicting_opinions,
                    decisions_generated=[primary_decision.to_dict()],
                    transformations_applied=[],
                    validation_status="BLOCKED_ON_EXECUTION",
                    delivery_status="ROLLED_BACK"
                )

        except Exception as e:
            pctx.state = PipelineState.FAILED
            pctx.errors.append(str(e))
            return FactoryExecutionReport(
                project_name=pctx.project_name,
                pipeline_status="FAILED",
                confidence_score=0.0,
                detected_issues=[{"error": str(e)}],
                decisions_generated=[],
                transformations_applied=[],
                validation_status="ERROR",
                delivery_status="FAILED"
            )
