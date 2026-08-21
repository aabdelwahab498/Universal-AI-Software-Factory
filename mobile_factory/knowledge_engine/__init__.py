"""
Knowledge Engine Package (v1.0.0)
Public API exports for enterprise Knowledge Graph management, ontology definitions,
semantic vector search, specialized project/architecture/decision/bug/business memories,
recommendation generation, and continuous learning feedback loops.
"""

from mobile_factory.knowledge_engine.models import (
    KnowledgeNode,
    KnowledgeEdge,
    KnowledgeGraph,
    ProjectKnowledge,
    ArchitectureKnowledge,
    DecisionKnowledge,
    PatternKnowledge,
    BugKnowledge,
    TestKnowledge,
    BusinessKnowledge,
    GovernanceKnowledge,
    LearningFeedback,
    Recommendation,
    KnowledgeSearchResult,
    KnowledgeReport,
    NodeType,
    RelationType
)
from mobile_factory.knowledge_engine.ontology_builder import OntologyBuilder
from mobile_factory.knowledge_engine.entity_extractor import EntityExtractor
from mobile_factory.knowledge_engine.relationship_builder import RelationshipBuilder
from mobile_factory.knowledge_engine.knowledge_graph import KnowledgeGraphManager
from mobile_factory.knowledge_engine.project_memory import ProjectMemory
from mobile_factory.knowledge_engine.decision_memory import DecisionMemory
from mobile_factory.knowledge_engine.architecture_memory import ArchitectureMemory
from mobile_factory.knowledge_engine.code_pattern_memory import CodePatternMemory
from mobile_factory.knowledge_engine.bug_memory import BugMemory
from mobile_factory.knowledge_engine.test_memory import TestMemory
from mobile_factory.knowledge_engine.governance_memory import GovernanceMemory
from mobile_factory.knowledge_engine.business_memory import BusinessMemory
from mobile_factory.knowledge_engine.embedding_engine import EmbeddingEngine, BaseEmbeddingProvider, DeterministicEmbeddingProvider
from mobile_factory.knowledge_engine.semantic_search import SemanticSearch
from mobile_factory.knowledge_engine.recommendation_engine import RecommendationEngine
from mobile_factory.knowledge_engine.learning_engine import LearningEngine
from mobile_factory.knowledge_engine.feedback_engine import FeedbackEngine
from mobile_factory.knowledge_engine.knowledge_pipeline import KnowledgePipeline
from mobile_factory.knowledge_engine.pipeline_adapter import KnowledgePipelineAdapter
from mobile_factory.knowledge_engine.report_builder import KnowledgeReportBuilder

__all__ = [
    "KnowledgeNode",
    "KnowledgeEdge",
    "KnowledgeGraph",
    "ProjectKnowledge",
    "ArchitectureKnowledge",
    "DecisionKnowledge",
    "PatternKnowledge",
    "BugKnowledge",
    "TestKnowledge",
    "BusinessKnowledge",
    "GovernanceKnowledge",
    "LearningFeedback",
    "Recommendation",
    "KnowledgeSearchResult",
    "KnowledgeReport",
    "NodeType",
    "RelationType",
    "OntologyBuilder",
    "EntityExtractor",
    "RelationshipBuilder",
    "KnowledgeGraphManager",
    "ProjectMemory",
    "DecisionMemory",
    "ArchitectureMemory",
    "CodePatternMemory",
    "BugMemory",
    "TestMemory",
    "GovernanceMemory",
    "BusinessMemory",
    "EmbeddingEngine",
    "BaseEmbeddingProvider",
    "DeterministicEmbeddingProvider",
    "SemanticSearch",
    "RecommendationEngine",
    "LearningEngine",
    "FeedbackEngine",
    "KnowledgePipeline",
    "KnowledgePipelineAdapter",
    "KnowledgeReportBuilder"
]
