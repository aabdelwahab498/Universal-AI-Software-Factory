"""
Global Pattern Engine Models (v1.0.0)
Defines strongly-typed dataclasses for mined engineering patterns, architecture/tech/design/security/performance/business records,
correlations, domain clusters, trends, anomalies, ranked recommendations, pattern confidence ratings, and reports.
"""

from __future__ import annotations
import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from enum import Enum


class PatternCategory(str, Enum):
    ARCHITECTURE = "ARCHITECTURE"
    TECHNOLOGY = "TECHNOLOGY"
    DESIGN_PATTERN = "DESIGN_PATTERN"
    SECURITY = "SECURITY"
    PERFORMANCE = "PERFORMANCE"
    BUSINESS = "BUSINESS"
    BUG = "BUG"
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"


@dataclass
class MinedPattern:
    """Base model for a discovered engineering pattern."""
    pattern_id: str
    category: PatternCategory
    name: str
    description: str
    success_frequency: float = 0.95
    failure_frequency: float = 0.05
    scalability_score: float = 0.90
    maintainability_score: float = 0.92
    cost_efficiency_score: float = 0.88
    security_impact_score: float = 0.95
    evidence_project_count: int = 10
    confidence_score: float = 0.95
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ArchitecturePatternRecord:
    """Record for an mined architectural style."""
    pattern_id: str
    architecture_name: str  # Clean Architecture, Microservices, DDD, CQRS, etc.
    success_rate: float = 0.95
    defect_rate: float = 0.04
    technical_debt_score: float = 0.10
    scalability_rating: float = 0.95
    deployment_complexity: str = "MEDIUM"  # LOW, MEDIUM, HIGH
    latency_p99_ms: float = 45.0
    recovery_time_sec: float = 5.0
    team_productivity_index: float = 1.30
    evolution_score: float = 0.96


@dataclass
class TechnologyPatternRecord:
    """Record for technology stack effectiveness."""
    tech_id: str
    category: str  # FRONTEND, BACKEND, DATABASE, INFRASTRUCTURE, CLOUD, AI
    technology_name: str  # React, Flutter, FastAPI, PostgreSQL, Kubernetes, Gemini, etc.
    adoption_rate_pct: float = 45.0
    stability_score: float = 0.96
    performance_rating: float = 0.94
    cost_usd_per_month: float = 120.0
    roi_multiplier: float = 3.5
    developer_productivity: float = 1.35


@dataclass
class DesignPatternRecord:
    """Record for mined software design pattern."""
    pattern_id: str
    pattern_name: str  # Repository, Unit of Work, Retry, Circuit Breaker, Saga, Outbox, Cache Aside
    usage_frequency: int = 15
    reusability_score: float = 0.98
    impact_description: str = ""


@dataclass
class SecurityPatternRecord:
    """Record for security & governance pattern."""
    security_id: str
    policy_name: str
    compliance_standard: str  # GDPR, SOC2, HIPAA
    violation_prevention_rate: float = 0.99
    risk_mitigation_score: float = 0.96


@dataclass
class PerformancePatternRecord:
    """Record for performance & scaling pattern."""
    perf_id: str
    component_name: str
    latency_p50_ms: float = 10.0
    latency_p99_ms: float = 40.0
    throughput_rps: float = 5000.0
    memory_allocation_mb: float = 256.0


@dataclass
class BusinessPatternRecord:
    """Record for business model & monetization pattern."""
    biz_id: str
    monetization_model: str  # SaaS Subscription, Marketplace Commission, Usage-Based
    avg_mrr_usd: float = 50000.0
    avg_roi_pct: float = 320.0
    burn_rate_usd: float = 15000.0
    customer_retention_pct: float = 92.0


@dataclass
class BugPatternRecord:
    """Record for recurring bug and root cause patterns."""
    bug_pattern_id: str
    bug_type: str
    root_cause: str
    affected_stack: str
    frequency_count: int = 3
    repair_success_rate: float = 0.95


@dataclass
class SuccessPatternRecord:
    """Record for high-performing success configurations."""
    success_id: str
    title: str
    architecture: str
    tech_stack: List[str]
    roi_pct: float = 400.0
    delivery_weeks: float = 4.0
    quality_score: float = 0.98


@dataclass
class FailurePatternRecord:
    """Record for recurring failure modes and recovery probabilities."""
    failure_id: str
    failure_mode: str  # Deadlock, Memory Leak, DB Bottleneck, Circular Dep, Prompt Failure
    root_cause: str
    recovery_success_rate: float = 0.92
    repair_probability: float = 0.95


@dataclass
class CorrelationRecord:
    """Discovered engineering correlation relationship."""
    correlation_id: str
    entity_a: str
    entity_b: str
    correlation_strength: float = 0.88  # -1.0 to +1.0
    relationship_type: str = "POSITIVE_SYNERGY"
    evidence_projects: List[str] = field(default_factory=list)


@dataclass
class ClusterRecord:
    """Domain cluster of similar historical projects."""
    cluster_id: str
    domain_name: str  # Healthcare, ERP, Marketplace, AI SaaS, FinTech, EdTech, IoT, Logistics
    project_ids: List[str] = field(default_factory=list)
    common_technologies: List[str] = field(default_factory=list)
    avg_quality_score: float = 0.95


@dataclass
class TrendForecast:
    """Long-term technology or architecture trend forecast."""
    forecast_id: str
    technology_or_arch: str
    current_adoption_pct: float = 30.0
    projected_adoption_pct: float = 65.0
    trend_direction: str = "RISING"  # RISING, STABLE, DECLINING
    timeframe_months: int = 12


@dataclass
class AnomalyRecord:
    """Statistical anomaly in performance or quality."""
    anomaly_id: str
    metric_name: str
    expected_range: str
    observed_value: float
    severity: str = "WARNING"


@dataclass
class RankedRecommendation:
    """Ranked engineering recommendation."""
    rank: int
    category: str
    title: str
    recommended_option: str
    score: float
    confidence: float
    evidence_count: int
    business_value_score: float


@dataclass
class PatternConfidence:
    """Confidence rating for a mined pattern."""
    pattern_id: str
    confidence_score: float = 0.95
    evidence_project_count: int = 10
    reliability_score: float = 0.96
    applicability: str = "UNIVERSAL"


@dataclass
class PatternReport:
    """Executive Global Pattern Mining Report."""
    report_id: str
    total_projects_analyzed: int
    total_patterns_mined: int
    technology_rankings: List[TechnologyPatternRecord]
    architecture_rankings: List[ArchitecturePatternRecord]
    correlations: List[CorrelationRecord]
    clusters: List[ClusterRecord]
    trend_forecasts: List[TrendForecast]
    success_patterns: List[SuccessPatternRecord]
    failure_patterns: List[FailurePatternRecord]
    top_recommendations: List[RankedRecommendation]
    generated_at: float = field(default_factory=time.time)
