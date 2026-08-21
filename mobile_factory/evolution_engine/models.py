"""
Evolution Engine Models (v1.0.0)
Defines dataclasses for performance metrics, strategy analysis, improvement opportunities,
evolution candidates, A/B test experiments, simulation validation, confidence scores,
rollback records, and executive evolution reports.
"""

from __future__ import annotations
import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from enum import Enum


class EvolutionStatus(str, Enum):
    IDLE = "IDLE"
    ANALYZING = "ANALYZING"
    OPTIMIZING = "OPTIMIZING"
    VALIDATING = "VALIDATING"
    DEPLOYED = "DEPLOYED"
    ROLLED_BACK = "ROLLED_BACK"


@dataclass
class EngineMetrics:
    """Performance telemetry gathered from an individual engine."""
    engine_name: str
    success_rate: float = 0.95
    repair_rate: float = 0.90
    bug_frequency: float = 0.05
    quality_score: float = 0.95
    latency_ms: float = 45.0
    memory_mb: float = 256.0
    ai_cost_usd: float = 0.15
    productivity_index: float = 1.25
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PerformanceSnapshot:
    """Aggregated performance snapshot across all factory subsystems."""
    snapshot_id: str
    timestamp: float = field(default_factory=time.time)
    overall_success_rate: float = 0.95
    overall_quality_score: float = 0.95
    total_ai_cost_usd: float = 1.50
    developer_productivity_index: float = 1.25
    engine_metrics: Dict[str, EngineMetrics] = field(default_factory=dict)


@dataclass
class StrategyAnalysis:
    """Analysis of historical decision and architectural strategy outcomes."""
    strategy_name: str
    success_count: int = 10
    failure_count: int = 1
    win_rate: float = 0.909
    scalability_rating: float = 0.95
    top_performing_technologies: List[str] = field(default_factory=list)
    failed_patterns: List[str] = field(default_factory=list)


@dataclass
class ImprovementOpportunity:
    """Discovered optimization opportunity."""
    opportunity_id: str
    category: str  # ARCHITECTURE, CODE_GEN, PROMPT, WORKFLOW, GOVERNANCE, BUSINESS
    title: str
    description: str
    current_metric_value: float
    target_metric_value: float
    estimated_impact_pct: float = 15.0
    priority: str = "HIGH"  # CRITICAL, HIGH, MEDIUM, LOW


@dataclass
class EvolutionStrategy:
    """Candidate strategy modification."""
    strategy_id: str
    category: str
    target_component: str
    proposed_change: str
    rationale: str
    version: str = "2.0.0"
    is_active: bool = False


@dataclass
class PromptCandidate:
    """Variant prompt candidate for A/B testing."""
    prompt_id: str
    variant_name: str  # Variant A, B, C
    prompt_text: str
    performance_score: float = 0.0
    tokens_used: int = 500
    win_rate: float = 0.0


@dataclass
class ABTestExperiment:
    """A/B Testing experiment across candidates."""
    experiment_id: str
    target_engine: str
    variant_a: PromptCandidate
    variant_b: PromptCandidate
    variant_c: Optional[PromptCandidate] = None
    winning_variant_id: Optional[str] = None
    confidence_level: float = 0.95
    is_completed: bool = False


@dataclass
class ABTestResult:
    """Result of an A/B test run."""
    experiment_id: str
    winner_variant_name: str
    improvement_pct: float
    confidence_level: float


@dataclass
class SimulationValidationResult:
    """Digital Twin validation of proposed evolution before live deployment."""
    validation_id: str
    strategy_id: str
    is_valid: bool
    simulated_latency_ms: float
    simulated_risk_score: float
    simulated_cost_usd: float
    validation_comment: str


@dataclass
class ConfidenceScore:
    """Multi-factor confidence rating for an optimization."""
    optimization_id: str
    overall_confidence: float = 0.95
    risk_score: float = 0.05
    expected_improvement_pct: float = 20.0
    rollback_safety_score: float = 0.98


@dataclass
class RollbackRecord:
    """Record of an automated rollback event."""
    rollback_id: str
    strategy_id: str
    reason: str
    reverted_at: float = field(default_factory=time.time)
    status: str = "SUCCESS"


@dataclass
class EvolutionReport:
    """Executive Self-Evolution Report."""
    report_id: str
    status: EvolutionStatus
    performance_snapshot: PerformanceSnapshot
    improvement_opportunities: List[ImprovementOpportunity]
    deployed_optimizations: List[EvolutionStrategy]
    ab_test_results: List[ABTestResult]
    rollback_history: List[RollbackRecord]
    architecture_evolution_summary: str
    prompt_evolution_summary: str
    policy_evolution_summary: str
    future_recommendations: List[str]
    generated_at: float = field(default_factory=time.time)


@dataclass
class AgentPerformanceRecord:
    """Performance evaluation record for an autonomous AI agent in the Software Council."""
    agent_role: str
    accuracy_score: float = 98.0
    decision_quality_score: float = 98.0
    review_quality_score: float = 98.0
    failure_rate: float = 0.5
    recommendation: str = ""

