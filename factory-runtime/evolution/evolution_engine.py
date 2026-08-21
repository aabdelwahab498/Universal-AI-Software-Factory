from pathlib import Path
from typing import Dict, Any, List, Optional

from events.event_bus import (
    EventBus,
    EvolutionStarted,
    PerformanceAnalyzed,
    FailureDetected,
    OptimizationSuggested,
    AgentImproved,
    WorkflowOptimized,
    PromptUpdated,
    ExperimentCompleted,
    EvolutionCompleted
)

from agent_runtime.agent_manager import AgentManager
from knowledge.knowledge_engine import KnowledgeEngine
from collaboration.collaboration_engine import CollaborationEngine
from project_engine.project_intelligence import ProjectIntelligence
from security.security_engine import SecurityEngine
from execution.execution_engine import RuntimeExecutionEngine

from .performance_analyzer import PerformanceAnalyzer, PerformanceScore
from .telemetry_analyzer import TelemetryAnalyzer, TelemetrySummary
from .failure_analyzer import FailureAnalyzer, RootCauseAnalysis
from .optimization_engine import OptimizationEngine, MasterOptimizationPlan
from .agent_optimizer import AgentOptimizer, AgentVersion
from .workflow_optimizer import WorkflowOptimizer, WorkflowOptimizationPlan
from .prompt_optimizer import PromptOptimizer, PromptVersion
from .strategy_engine import StrategyEngine, EvolutionStrategyType, StrategyProfile
from .experiment_manager import ExperimentManager, ExperimentRecord
from .feedback_engine import FeedbackEngine, FeedbackSignal
from .learning_memory import LearningMemory, LearningPattern
from .improvement_registry import ImprovementRegistry, ImprovementRecord
from .evolution_policy import EvolutionPolicy, PolicyCheckResult
from .recommendation_engine import RecommendationEngine, SystemRecommendation
from .benchmark_engine import BenchmarkEngine, BenchmarkReport
from .evolution_reporter import EvolutionReporter, EvolutionReport

class EvolutionEngine:
    """
    Master Gateway & Facade for the Self Improvement & Evolution Engine (Runtime v0.12.0).
    Orchestrates performance telemetry analysis, Root Cause Analysis (RCA), multi-tier optimizations
    (Agents v1 -> v2, Workflows, Prompts), controlled A/B experiments, evolution policy guardrails,
    learning pattern storage in Knowledge Engine, benchmarks, and evolution reports.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        workspace_root: Optional[Path] = None,
        agent_manager: Optional[AgentManager] = None,
        knowledge_engine: Optional[KnowledgeEngine] = None,
        collaboration_engine: Optional[CollaborationEngine] = None,
        project_intelligence: Optional[ProjectIntelligence] = None,
        security_engine: Optional[SecurityEngine] = None,
        execution_engine: Optional[RuntimeExecutionEngine] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()

        self.agent_manager = agent_manager or AgentManager(event_bus=self.event_bus, workspace_root=self.workspace_root)
        self.knowledge_engine = knowledge_engine or KnowledgeEngine(event_bus=self.event_bus, workspace_root=self.workspace_root)
        self.collaboration_engine = collaboration_engine or CollaborationEngine(event_bus=self.event_bus, workspace_root=self.workspace_root)
        self.project_intelligence = project_intelligence or ProjectIntelligence(event_bus=self.event_bus, workspace_root=self.workspace_root)
        self.security_engine = security_engine or SecurityEngine(event_bus=self.event_bus, workspace_root=self.workspace_root)
        self.execution_engine = execution_engine or RuntimeExecutionEngine(event_bus=self.event_bus)

        self.performance_analyzer = PerformanceAnalyzer()
        self.telemetry_analyzer = TelemetryAnalyzer()
        self.failure_analyzer = FailureAnalyzer()
        self.optimization_engine = OptimizationEngine()
        self.strategy_engine = StrategyEngine()
        self.experiment_manager = ExperimentManager()
        self.feedback_engine = FeedbackEngine()
        self.learning_memory = LearningMemory(knowledge_engine=self.knowledge_engine)
        self.improvement_registry = ImprovementRegistry()
        self.evolution_policy = EvolutionPolicy()
        self.recommendation_engine = RecommendationEngine()
        self.benchmark_engine = BenchmarkEngine()
        self.evolution_reporter = EvolutionReporter()

    def analyze_system_performance(self, agent_id: str, success_count: int, failure_count: int, avg_execution_ms: float) -> PerformanceScore:
        self.event_bus.publish_sync(EvolutionStarted(payload={"action": "performance_analysis"}))
        score = self.performance_analyzer.analyze_agent_performance(agent_id, success_count, failure_count, avg_execution_ms, token_usage=500)
        self.event_bus.publish_sync(PerformanceAnalyzed(payload={"agent_id": agent_id, "score": score.overall_score}))
        return score

    def analyze_task_failure(self, task_name: str, error_msg: str) -> RootCauseAnalysis:
        rca = self.failure_analyzer.analyze_failure(task_name, error_msg)
        self.event_bus.publish_sync(FailureDetected(payload={"task_name": task_name, "problem": rca.problem}))
        return rca

    def evolve_agent_version(self, agent_id: str, current_version: str, instructions: str, score: float) -> AgentVersion:
        policy_res = self.evolution_policy.check_improvement(agent_id, "evolve_agent")
        if not policy_res.allowed:
            raise PermissionError(policy_res.reason)

        agent_ver = self.optimization_engine.agent_optimizer.evolve_agent(agent_id, current_version, instructions, score, "Enhanced test coverage")
        self.improvement_registry.register_improvement(agent_id, f"Evolved to version {agent_ver.version}")
        self.event_bus.publish_sync(AgentImproved(payload={"agent_id": agent_id, "version": agent_ver.version}))
        return agent_ver

    def run_ab_experiment(self, experiment_name: str, baseline_score: float, candidate_score: float) -> ExperimentRecord:
        exp = self.experiment_manager.start_experiment(experiment_name, "Strategy A", "Strategy B", baseline_score)
        evaluated = self.experiment_manager.evaluate_experiment(exp.experiment_id, candidate_score)
        self.event_bus.publish_sync(ExperimentCompleted(payload={"experiment_id": exp.experiment_id, "decision": evaluated.decision}))
        return evaluated

    def run_full_evolution_cycle(
        self,
        agent_id: str,
        current_version: str,
        instructions: str,
        success_count: int,
        failure_count: int
    ) -> EvolutionReport:
        self.event_bus.publish_sync(EvolutionStarted(payload={"cycle": "full"}))

        # 1. Performance analysis
        score = self.analyze_system_performance(agent_id, success_count, failure_count, 1500.0)

        # 2. Evolve agent
        agent_ver = self.evolve_agent_version(agent_id, current_version, instructions, score.overall_score)

        # 3. Benchmark
        bm = self.benchmark_engine.run_benchmark(accuracy=score.accuracy, speed=score.speed, quality=score.quality)

        # 4. Generate recommendations
        recs = self.recommendation_engine.generate_recommendations(failed_tasks_count=failure_count, avg_latency_ms=1500.0)

        # 5. Generate report
        report = self.evolution_reporter.generate_report(
            improvements=[f"Evolved agent '{agent_id}' to version {agent_ver.version}"],
            problems=[f"Execution failure count: {failure_count}"] if failure_count > 0 else [],
            recommendations=recs,
            benchmark=bm
        )

        self.event_bus.publish_sync(EvolutionCompleted(payload={"overall_benchmark": bm.overall_benchmark}))
        return report
