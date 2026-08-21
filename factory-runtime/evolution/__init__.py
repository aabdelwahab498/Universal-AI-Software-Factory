"""
Self Improvement & Evolution Engine Package for Universal AI Software Factory.
"""
from .performance_analyzer import PerformanceScore, PerformanceAnalyzer
from .telemetry_analyzer import TelemetrySummary, TelemetryAnalyzer
from .failure_analyzer import RootCauseAnalysis, FailureAnalyzer
from .agent_optimizer import AgentVersion, AgentOptimizer
from .workflow_optimizer import WorkflowOptimizationPlan, WorkflowOptimizer
from .prompt_optimizer import PromptVersion, PromptOptimizer
from .optimization_engine import MasterOptimizationPlan, OptimizationEngine
from .strategy_engine import EvolutionStrategyType, StrategyProfile, StrategyEngine
from .experiment_manager import ExperimentRecord, ExperimentManager
from .feedback_engine import FeedbackSignal, FeedbackEngine
from .learning_memory import LearningPattern, LearningMemory
from .improvement_registry import ImprovementRecord, ImprovementRegistry
from .evolution_policy import PolicyCheckResult, EvolutionPolicy
from .recommendation_engine import SystemRecommendation, RecommendationEngine
from .benchmark_engine import BenchmarkReport, BenchmarkEngine
from .evolution_reporter import EvolutionReport, EvolutionReporter
from .evolution_engine import EvolutionEngine

__all__ = [
    "PerformanceScore",
    "PerformanceAnalyzer",
    "TelemetrySummary",
    "TelemetryAnalyzer",
    "RootCauseAnalysis",
    "FailureAnalyzer",
    "AgentVersion",
    "AgentOptimizer",
    "WorkflowOptimizationPlan",
    "WorkflowOptimizer",
    "PromptVersion",
    "PromptOptimizer",
    "MasterOptimizationPlan",
    "OptimizationEngine",
    "EvolutionStrategyType",
    "StrategyProfile",
    "StrategyEngine",
    "ExperimentRecord",
    "ExperimentManager",
    "FeedbackSignal",
    "FeedbackEngine",
    "LearningPattern",
    "LearningMemory",
    "ImprovementRecord",
    "ImprovementRegistry",
    "PolicyCheckResult",
    "EvolutionPolicy",
    "SystemRecommendation",
    "RecommendationEngine",
    "BenchmarkReport",
    "BenchmarkEngine",
    "EvolutionReport",
    "EvolutionReporter",
    "EvolutionEngine"
]
