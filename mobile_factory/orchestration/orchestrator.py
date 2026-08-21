"""
Multi-Agent Orchestrator Facade (v1.0.0)
Coordinates FlutterArchitectAgent and FlutterQualityAgent execution, multi-agent result aggregation, consensus evaluation, and report generation.
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.core.context import ExecutionContext
from mobile_factory.agents.context import AgentContext, ProjectContext, TaskContext
from mobile_factory.agents.protocol import AgentRequest, AgentResponse
from mobile_factory.agents.runtime import AgentRuntime
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider
from mobile_factory.analyzers.semantic_analyzer import DartSemanticAnalyzer
from mobile_factory.orchestration.coordinator import AgentCoordinator
from mobile_factory.orchestration.aggregator import AgentResultAggregator, UnifiedAnalysisResult
from mobile_factory.orchestration.priority_evaluator import PriorityEvaluator
from mobile_factory.orchestration.consensus_engine import ConsensusEngine, ConsensusDecision
from mobile_factory.orchestration.report_builder import IntelligenceReportBuilder, EngineeringIntelligenceReport


class MultiAgentOrchestrator:
    """
    Facade: MultiAgentOrchestrator

    Responsibilities:
        Coordinates multi-agent analysis sessions.
        Instantiates DartSemanticAnalyzer to parse project source code.
        Runs FlutterArchitectAgent and FlutterQualityAgent via AgentCoordinator.
        Aggregates outputs, runs ConsensusEngine, ranks recommendations, and generates EngineeringIntelligenceReport.
    """

    def __init__(
        self,
        runtime: Optional[AgentRuntime] = None,
        semantic_analyzer: Optional[DartSemanticAnalyzer] = None,
        aggregator: Optional[AgentResultAggregator] = None,
        consensus_engine: Optional[ConsensusEngine] = None,
        report_builder: Optional[IntelligenceReportBuilder] = None
    ) -> None:
        self.runtime = runtime or AgentRuntime()
        self.coordinator = AgentCoordinator(self.runtime)
        self.semantic_analyzer = semantic_analyzer or DartSemanticAnalyzer()
        self.aggregator = aggregator or AgentResultAggregator()
        self.consensus_engine = consensus_engine or ConsensusEngine()
        self.report_builder = report_builder or IntelligenceReportBuilder()

    def run_multi_agent_analysis(
        self,
        project_path: Path,
        context: ExecutionContext
    ) -> EngineeringIntelligenceReport:
        """
        Executes a complete multi-agent analysis pipeline across target project_path.

        Returns:
            EngineeringIntelligenceReport containing consensus decisions and ranked recommendations.
        """
        # 1. Execute semantic analysis to build project SemanticProjectModel
        model = self.semantic_analyzer.analyze_semantic_project(project_path, context)
        provider = SemanticKnowledgeProvider(model)

        # 2. Build AgentContext
        p_ctx = ProjectContext(project_name=model.project_name, workspace_root=project_path)
        t_ctx = TaskContext(goal="Multi-Agent Architectural & Quality Analysis")
        agent_ctx = AgentContext(project_context=p_ctx, task_context=t_ctx, knowledge_provider=provider)

        # 3. Ensure agents are registered in AgentRuntime
        self._ensure_agents_registered()

        # 4. Dispatch requests to registered agents via AgentCoordinator
        responses: List[AgentResponse] = []

        req_arch = AgentRequest(task_action="ANALYZE_ARCHITECTURE", parameters={"knowledge_provider": provider})
        resp_arch = self.coordinator.dispatch_request("flutter_architect_agent", req_arch, agent_ctx)
        responses.append(resp_arch)

        req_qual = AgentRequest(task_action="EVALUATE_QUALITY", parameters={"knowledge_provider": provider})
        resp_qual = self.coordinator.dispatch_request("flutter_quality_agent", req_qual, agent_ctx)
        responses.append(resp_qual)

        # 5. Aggregate agent outputs
        unified_result = self.aggregator.aggregate(model.project_name, responses)

        # 6. Run ConsensusEngine
        consensus_decisions = self.consensus_engine.evaluate_consensus(unified_result)

        # 7. Record decisions in AgentMemory
        from mobile_factory.agents.decision import Decision, DecisionResult
        for cdec in consensus_decisions:
            dec_obj = Decision(
                action=cdec.unified_action,
                reasoning=cdec.reasoning,
                confidence=cdec.consensus_confidence,
                affected_components=cdec.affected_components
            )
            dec_res = DecisionResult(decision=dec_obj, status="EXECUTED")
            self.runtime.memory.decisions.add_decision(dec_res)

        # 8. Build master EngineeringIntelligenceReport
        report = self.report_builder.build_report(unified_result, consensus_decisions)

        context.add_diagnostic(f"Multi-Agent Orchestration completed for '{model.project_name}'. Generated {len(consensus_decisions)} consensus decisions.")
        return report

    def _ensure_agents_registered(self) -> None:
        """Helper registering FlutterArchitectAgent and FlutterQualityAgent if missing."""
        if not self.runtime.registry.get_agent("flutter_architect_agent"):
            from mobile_factory.agents.architect import FlutterArchitectAgent
            self.runtime.register_agent(FlutterArchitectAgent())

        if not self.runtime.registry.get_agent("flutter_quality_agent"):
            from mobile_factory.agents.quality import FlutterQualityAgent
            self.runtime.register_agent(FlutterQualityAgent())
