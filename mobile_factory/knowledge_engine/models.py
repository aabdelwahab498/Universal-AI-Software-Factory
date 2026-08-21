"""
Knowledge Engine Models (v1.0.0)
Defines dataclasses for knowledge representation, graph entities, edge relationships,
memories, embeddings, recommendations, and learning feedback.
"""

from __future__ import annotations
import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from enum import Enum


class NodeType(str, Enum):
    PROJECT = "PROJECT"
    FEATURE = "FEATURE"
    REQUIREMENT = "REQUIREMENT"
    USER_STORY = "USER_STORY"
    EPIC = "EPIC"
    ARCHITECTURE = "ARCHITECTURE"
    BOUNDED_CONTEXT = "BOUNDED_CONTEXT"
    AGGREGATE = "AGGREGATE"
    ENTITY = "ENTITY"
    VALUE_OBJECT = "VALUE_OBJECT"
    REPOSITORY = "REPOSITORY"
    API = "API"
    DATABASE = "DATABASE"
    TABLE = "TABLE"
    SERVICE = "SERVICE"
    CONTROLLER = "CONTROLLER"
    AGENT = "AGENT"
    PROMPT = "PROMPT"
    WORKFLOW = "WORKFLOW"
    PIPELINE = "PIPELINE"
    DEPLOYMENT = "DEPLOYMENT"
    DOCKER = "DOCKER"
    KUBERNETES = "KUBERNETES"
    REDIS = "REDIS"
    KAFKA = "KAFKA"
    RABBITMQ = "RABBITMQ"
    SECURITY_POLICY = "SECURITY_POLICY"
    BUSINESS_RULE = "BUSINESS_RULE"
    RISK = "RISK"
    BUG = "BUG"
    FAILURE = "FAILURE"
    REPAIR = "REPAIR"
    OPTIMIZATION = "OPTIMIZATION"
    ROI = "ROI"
    GOVERNANCE_RULE = "GOVERNANCE_RULE"
    TEST_CASE = "TEST_CASE"
    PERFORMANCE_METRIC = "PERFORMANCE_METRIC"


class RelationType(str, Enum):
    USES = "USES"
    DEPENDS_ON = "DEPENDS_ON"
    GENERATES = "GENERATES"
    IMPLEMENTS = "IMPLEMENTS"
    VIOLATES = "VIOLATES"
    FIXES = "FIXES"
    REQUIRES = "REQUIRES"
    OPTIMIZES = "OPTIMIZES"
    DEPLOYS_TO = "DEPLOYS_TO"
    COMMUNICATES_WITH = "COMMUNICATES_WITH"
    OWNS = "OWNS"
    INHERITS = "INHERITS"
    CALLS = "CALLS"
    RELATES_TO = "RELATES_TO"


@dataclass
class KnowledgeNode:
    """A single entity node in the Knowledge Graph."""
    node_id: str
    node_type: NodeType
    name: str
    properties: Dict[str, Any] = field(default_factory=dict)
    embedding: List[float] = field(default_factory=list)
    confidence: float = 1.0
    created_at: float = field(default_factory=time.time)


@dataclass
class KnowledgeEdge:
    """A directional relationship edge between two KnowledgeNodes."""
    edge_id: str
    source_id: str
    target_id: str
    relation_type: RelationType
    weight: float = 1.0
    properties: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)


@dataclass
class ProjectKnowledge:
    """Comprehensive knowledge snapshot for a project."""
    project_id: str
    project_name: str
    domain: str
    architecture_type: str
    features: List[str] = field(default_factory=list)
    tech_stack: List[str] = field(default_factory=list)
    quality_score: float = 0.95
    cost_usd: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ArchitectureKnowledge:
    """Architectural pattern & decision knowledge."""
    arch_id: str
    pattern_name: str  # Microservices, Monolith, DDD, CQRS, etc.
    description: str
    components: List[str] = field(default_factory=list)
    success_rate: float = 0.95
    latency_p99_ms: float = 50.0
    scalability_score: float = 0.90


@dataclass
class DecisionKnowledge:
    """Engineering decision memory."""
    decision_id: str
    topic: str
    decision: str
    reason: str
    tradeoffs: List[str] = field(default_factory=list)
    confidence: float = 0.90
    outcome_rating: float = 0.95
    future_usefulness: float = 0.90


@dataclass
class PatternKnowledge:
    """Reusable software design pattern knowledge."""
    pattern_id: str
    pattern_name: str  # Repository, DI, Retry, Circuit Breaker, etc.
    category: str
    code_template: str = ""
    success_count: int = 1
    reusability_score: float = 0.95


@dataclass
class BugKnowledge:
    """Bug, root cause, and repair memory."""
    bug_id: str
    bug_type: str
    root_cause: str
    repair_action: str
    affected_component: str
    repair_success_rate: float = 0.95
    recurrence_count: int = 1


@dataclass
class TestKnowledge:
    """Test suite and execution memory."""
    test_id: str
    test_type: str  # UNIT, INTEGRATION, PERFORMANCE, SECURITY
    suite_name: str
    total_tests: int
    pass_rate: float = 1.0
    coverage_pct: float = 90.0


@dataclass
class BusinessKnowledge:
    """Business economics & monetization memory."""
    biz_id: str
    monetization_model: str
    mrr: float = 0.0
    arr: float = 0.0
    roi_pct: float = 0.0
    burn_rate: float = 0.0
    market_success_rating: float = 0.90


@dataclass
class GovernanceKnowledge:
    """Governance, compliance, and policy audit memory."""
    gov_id: str
    compliance_standard: str
    violations_count: int = 0
    passed_policies: List[str] = field(default_factory=list)
    failed_policies: List[str] = field(default_factory=list)
    audit_score: float = 1.0


@dataclass
class LearningFeedback:
    """Feedback signal used to continuously train the knowledge engine."""
    feedback_id: str
    source_component: str
    target_node_id: str
    feedback_score: float  # -1.0 to +1.0
    comment: str = ""
    timestamp: float = field(default_factory=time.time)


@dataclass
class Recommendation:
    """Actionable engineering recommendation produced by the engine."""
    recommendation_id: str
    category: str
    title: str
    recommended_option: str
    justification: str
    confidence_score: float
    historical_evidence: List[str] = field(default_factory=list)


@dataclass
class KnowledgeSearchResult:
    """Search result from semantic or graph queries."""
    query: str
    matched_nodes: List[KnowledgeNode] = field(default_factory=list)
    similarity_scores: List[float] = field(default_factory=list)
    traversal_path: List[str] = field(default_factory=list)
    relevance_summary: str = ""


@dataclass
class KnowledgeGraph:
    """Graph structure containing nodes and edges."""
    nodes: Dict[str, KnowledgeNode] = field(default_factory=dict)
    edges: Dict[str, KnowledgeEdge] = field(default_factory=dict)
    adjacency: Dict[str, List[str]] = field(default_factory=dict)  # source_id -> edge_ids

    def add_node(self, node: KnowledgeNode) -> None:
        self.nodes[node.node_id] = node
        if node.node_id not in self.adjacency:
            self.adjacency[node.node_id] = []

    def add_edge(self, edge: KnowledgeEdge) -> None:
        self.edges[edge.edge_id] = edge
        if edge.source_id not in self.adjacency:
            self.adjacency[edge.source_id] = []
        self.adjacency[edge.source_id].append(edge.edge_id)


@dataclass
class KnowledgeReport:
    """Executive knowledge graph report."""
    report_id: str
    total_nodes: int
    total_edges: int
    node_counts_by_type: Dict[str, int]
    relation_counts_by_type: Dict[str, int]
    learning_metrics: Dict[str, float]
    recommendations: List[Recommendation]
    most_successful_architectures: List[str]
    most_common_bugs: List[str]
    most_successful_repairs: List[str]
    technology_trends: List[str]
    generated_at: float = field(default_factory=time.time)
