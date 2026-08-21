"""
Digital Twin & Simulation Engine Models (v1.0.0)
Defines dataclasses and data structures for building virtual representations of software projects and running multi-faceted predictive simulations.
"""

from __future__ import annotations
import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from enum import Enum


class SimulationStatus(str, Enum):
    IDLE = "IDLE"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class FailureType(str, Enum):
    DATABASE_FAILURE = "DATABASE_FAILURE"
    REDIS_FAILURE = "REDIS_FAILURE"
    API_GATEWAY_FAILURE = "API_GATEWAY_FAILURE"
    AUTH_FAILURE = "AUTH_FAILURE"
    LLM_FAILURE = "LLM_FAILURE"
    NETWORK_FAILURE = "NETWORK_FAILURE"
    DEPLOYMENT_FAILURE = "DEPLOYMENT_FAILURE"
    SCALING_FAILURE = "SCALING_FAILURE"
    SECURITY_INCIDENT = "SECURITY_INCIDENT"
    MEMORY_LEAK = "MEMORY_LEAK"
    DEADLOCK = "DEADLOCK"


class RecoveryStrategy(str, Enum):
    ROLLBACK = "ROLLBACK"
    CIRCUIT_BREAKER = "CIRCUIT_BREAKER"
    RETRY = "RETRY"
    FALLBACK = "FALLBACK"
    CACHE_SERVE = "CACHE_SERVE"
    REPLICA_PROMOTION = "REPLICA_PROMOTION"
    FAILOVER = "FAILOVER"
    BACKUP_RESTORE = "BACKUP_RESTORE"
    BLUE_GREEN = "BLUE_GREEN"
    CANARY = "CANARY"


@dataclass
class FailureScenario:
    """Specification of fault injection parameters."""
    failure_type: FailureType
    target_component: str
    trigger_step: int = 1
    severity: str = "HIGH"  # CRITICAL, HIGH, MEDIUM, LOW
    impact_duration_seconds: float = 30.0
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RecoveryScenario:
    """Specification of automated remediation actions."""
    strategy: RecoveryStrategy
    target_component: str
    trigger_condition: str
    auto_trigger: bool = True
    recovery_time_seconds: float = 5.0
    success_rate: float = 0.95
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SimulationMetric:
    """A single metric data point during simulation."""
    metric_name: str
    value: float
    unit: str
    timestamp: float = field(default_factory=time.time)
    category: str = "PERFORMANCE"  # PERFORMANCE, INFRASTRUCTURE, ECONOMIC, AGENT, RISK


@dataclass
class SimulationEvent:
    """An event emitted during simulation execution."""
    event_id: str
    event_type: str
    step: int
    source_component: str
    description: str
    timestamp: float = field(default_factory=time.time)
    severity: str = "INFO"  # INFO, WARNING, ERROR, CRITICAL
    payload: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SimulationState:
    """State snapshot of a simulation at a specific step/time."""
    step: int
    virtual_timestamp: float
    active_services: List[str] = field(default_factory=list)
    cpu_utilization_pct: float = 0.0
    memory_utilization_pct: float = 0.0
    queue_saturation_pct: float = 0.0
    active_failures: List[FailureType] = field(default_factory=list)
    active_recoveries: List[RecoveryStrategy] = field(default_factory=list)
    metrics: Dict[str, float] = field(default_factory=dict)


@dataclass
class SimulationTimeline:
    """Timeline recording sequence of steps, states, and events."""
    events: List[SimulationEvent] = field(default_factory=list)
    states: List[SimulationState] = field(default_factory=list)
    total_steps: int = 0
    duration_hours: float = 0.0


@dataclass
class ArchitectureSimulation:
    """Simulation output for architecture behaviour."""
    latency_p50_ms: float = 10.0
    latency_p99_ms: float = 100.0
    failure_propagation_score: float = 0.05
    database_contention_index: float = 0.1
    api_load_rps: float = 1000.0
    microservice_mesh_health: float = 0.99
    queue_saturation_pct: float = 5.0
    memory_usage_mb: float = 512.0
    cpu_usage_cores: float = 2.0
    scalability_score: float = 0.95
    bottlenecks: List[str] = field(default_factory=list)


@dataclass
class InfrastructureSimulation:
    """Simulation output for infrastructure load and scaling."""
    docker_containers_count: int = 4
    kubernetes_pods_count: int = 8
    scaling_throughput_rps: float = 5000.0
    load_balancer_health: float = 0.99
    redis_hit_rate_pct: float = 92.5
    rabbitmq_queue_depth: int = 10
    kafka_throughput_mbps: float = 25.0
    postgresql_iops: float = 1500.0
    fastapi_p99_ms: float = 45.0
    aspnet_p99_ms: float = 35.0
    flutter_backend_p99_ms: float = 50.0
    react_api_p99_ms: float = 40.0
    max_supported_concurrent_users: int = 100000


@dataclass
class EconomicSimulation:
    """Simulation output for financial and business projections."""
    monthly_revenue: float = 50000.0
    roi_percentage: float = 250.0
    mrr: float = 45000.0
    arr: float = 540000.0
    cash_flow: float = 30000.0
    burn_rate: float = 15000.0
    break_even_months: int = 6
    profit_margin_pct: float = 40.0
    market_adoption_rate_pct: float = 15.0
    growth_rate_pct: float = 25.0


@dataclass
class ResourceSimulation:
    """Resource allocation across compute, infrastructure, and personnel."""
    allocated_vcpu: float = 32.0
    allocated_ram_gb: float = 64.0
    monthly_cloud_cost_usd: float = 1200.0
    engineering_headcount: int = 6
    ai_agent_workers: int = 9
    resource_efficiency_score: float = 0.92


@dataclass
class RiskSimulation:
    """Risk analysis and propagation simulation."""
    technical_risk_score: float = 0.15
    operational_risk_score: float = 0.10
    financial_risk_score: float = 0.20
    compliance_risk_score: float = 0.05
    overall_risk_index: float = 0.125
    cascading_failure_likelihood: float = 0.08
    identified_risks: List[str] = field(default_factory=list)


@dataclass
class SimulationPrediction:
    """Predictive forecast synthesis."""
    future_timeline_days: int = 90
    risk_forecast: str = "LOW_RISK"
    performance_forecast: str = "HIGH_PERFORMANCE"
    cost_forecast_usd: float = 3600.0
    delivery_forecast_weeks: float = 4.0
    quality_forecast_score: float = 0.96
    security_forecast_score: float = 0.98
    key_findings: List[str] = field(default_factory=list)


@dataclass
class SimulationScenario:
    """Input scenario defining constraints and environment for simulation."""
    scenario_id: str
    scenario_name: str
    target_concurrent_users: int = 10000
    simulation_duration_steps: int = 100
    failure_scenarios: List[FailureScenario] = field(default_factory=list)
    recovery_scenarios: List[RecoveryScenario] = field(default_factory=list)
    market_volatility_pct: float = 0.05
    security_strictness: str = "HIGH"
    unprofitable_test: bool = False


@dataclass
class DigitalTwinSnapshot:
    """Immutable point-in-time snapshot of the Digital Twin."""
    snapshot_id: str
    timestamp: float = field(default_factory=time.time)
    project_name: str = "App"
    architecture_type: str = "MICROSERVICES"
    version: str = "1.0.0"
    health_score: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DigitalTwin:
    """
    Virtual representation of an entire software project.
    Aggregates product specification, architecture, delivery schedule, business model, governance rules, and AI agent council setup.
    """
    twin_id: str
    project_name: str
    idea_prompt: str
    architecture_type: str = "MICROSERVICES"
    security_level: str = "HIGH"
    compliance_standard: str = "GDPR"
    created_at: float = field(default_factory=time.time)
    
    # Internal component representations
    product_spec: Dict[str, Any] = field(default_factory=dict)
    architecture_spec: Dict[str, Any] = field(default_factory=dict)
    delivery_spec: Dict[str, Any] = field(default_factory=dict)
    business_spec: Dict[str, Any] = field(default_factory=dict)
    governance_spec: Dict[str, Any] = field(default_factory=dict)
    council_spec: Dict[str, Any] = field(default_factory=dict)
    
    # State tracking
    snapshots: List[DigitalTwinSnapshot] = field(default_factory=list)

    def create_snapshot(self) -> DigitalTwinSnapshot:
        snap = DigitalTwinSnapshot(
            snapshot_id=f"snap_{len(self.snapshots) + 1}_{int(time.time())}",
            project_name=self.project_name,
            architecture_type=self.architecture_type,
            metadata={"security_level": self.security_level}
        )
        self.snapshots.append(snap)
        return snap


@dataclass
class SimulationReport:
    """Comprehensive executive and technical simulation report."""
    report_id: str
    project_name: str
    status: SimulationStatus
    digital_twin: DigitalTwin
    scenario: SimulationScenario
    architecture_sim: ArchitectureSimulation
    infrastructure_sim: InfrastructureSimulation
    economic_sim: EconomicSimulation
    prediction: SimulationPrediction
    resource_sim: Optional[ResourceSimulation] = None
    risk_sim: Optional[RiskSimulation] = None
    optimizations: List[Dict[str, Any]] = field(default_factory=list)
    recovery_logs: List[Dict[str, Any]] = field(default_factory=list)
    mermaid_diagrams: Dict[str, str] = field(default_factory=dict)
    is_certified: bool = True
    generated_at: float = field(default_factory=time.time)
