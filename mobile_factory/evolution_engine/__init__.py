"""
Evolution Engine Package (v1.0.0)
Public API exports for self-evolving engineering intelligence, performance collection,
strategy analysis, improvement detection, domain-specific evolution modules,
benchmark tracking, A/B testing, simulation validation, confidence scoring, rollback,
continuous optimization, and self-evolution reporting.
"""

from mobile_factory.evolution_engine.models import (
    PerformanceSnapshot,
    EngineMetrics,
    StrategyAnalysis,
    ImprovementOpportunity,
    EvolutionStrategy,
    PromptCandidate,
    ABTestExperiment,
    ABTestResult,
    SimulationValidationResult,
    ConfidenceScore,
    RollbackRecord,
    EvolutionReport,
    EvolutionStatus,
    AgentPerformanceRecord
)
from mobile_factory.evolution_engine.performance_collector import PerformanceCollector
from mobile_factory.evolution_engine.metrics_engine import MetricsEngine
from mobile_factory.evolution_engine.strategy_analyzer import StrategyAnalyzer
from mobile_factory.evolution_engine.improvement_detector import ImprovementDetector
from mobile_factory.evolution_engine.architecture_evolution import ArchitectureEvolution
from mobile_factory.evolution_engine.code_generation_evolution import CodeGenerationEvolution
from mobile_factory.evolution_engine.verification_evolution import VerificationEvolution
from mobile_factory.evolution_engine.governance_evolution import GovernanceEvolution
from mobile_factory.evolution_engine.business_evolution import BusinessEvolution
from mobile_factory.evolution_engine.digital_twin_evolution import DigitalTwinEvolution
from mobile_factory.evolution_engine.knowledge_evolution import KnowledgeEvolution
from mobile_factory.evolution_engine.agent_evolution import AgentEvolution
from mobile_factory.evolution_engine.agent_performance import AgentPerformanceTracker
from mobile_factory.evolution_engine.prompt_evolution import PromptEvolution
from mobile_factory.evolution_engine.policy_evolution import PolicyEvolution
from mobile_factory.evolution_engine.workflow_evolution import WorkflowEvolution
from mobile_factory.evolution_engine.decision_evolution import DecisionEvolution
from mobile_factory.evolution_engine.benchmark_engine import BenchmarkEngine
from mobile_factory.evolution_engine.ab_testing_engine import ABTestingEngine
from mobile_factory.evolution_engine.simulation_validator import SimulationValidator
from mobile_factory.evolution_engine.confidence_engine import ConfidenceEngine
from mobile_factory.evolution_engine.rollback_engine import RollbackEngine
from mobile_factory.evolution_engine.continuous_optimizer import ContinuousOptimizer
from mobile_factory.evolution_engine.evolution_pipeline import EvolutionPipeline
from mobile_factory.evolution_engine.pipeline_adapter import EvolutionPipelineAdapter
from mobile_factory.evolution_engine.report_builder import EvolutionReportBuilder

__all__ = [
    "PerformanceSnapshot",
    "EngineMetrics",
    "StrategyAnalysis",
    "ImprovementOpportunity",
    "EvolutionStrategy",
    "PromptCandidate",
    "ABTestExperiment",
    "ABTestResult",
    "SimulationValidationResult",
    "ConfidenceScore",
    "RollbackRecord",
    "EvolutionReport",
    "EvolutionStatus",
    "AgentPerformanceRecord",
    "AgentPerformanceTracker",
    "PerformanceCollector",
    "MetricsEngine",
    "StrategyAnalyzer",
    "ImprovementDetector",
    "ArchitectureEvolution",
    "CodeGenerationEvolution",
    "VerificationEvolution",
    "GovernanceEvolution",
    "BusinessEvolution",
    "DigitalTwinEvolution",
    "KnowledgeEvolution",
    "AgentEvolution",
    "PromptEvolution",
    "PolicyEvolution",
    "WorkflowEvolution",
    "DecisionEvolution",
    "BenchmarkEngine",
    "ABTestingEngine",
    "SimulationValidator",
    "ConfidenceEngine",
    "RollbackEngine",
    "ContinuousOptimizer",
    "EvolutionPipeline",
    "EvolutionPipelineAdapter",
    "EvolutionReportBuilder"
]
