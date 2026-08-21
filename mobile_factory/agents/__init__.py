"""
Mobile Factory AI Agents Infrastructure Package (v1.0.0)
Exposes AgentRuntime, AgentRegistry, AgentExecutor, AgentLifecycleManager, AgentContext,
SemanticKnowledgeProvider, AgentMemory, DecisionFramework, and Agent Protocol.
"""

from __future__ import annotations

from mobile_factory.agents.protocol import AgentMessage, AgentRequest, AgentResponse
from mobile_factory.agents.decision import Decision, DecisionResult, DecisionContext, DecisionEvaluator
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider, SemanticContextResolver
from mobile_factory.agents.context import ProjectContext, TaskContext, AgentContext, ExecutionContextBridge
from mobile_factory.agents.memory import ConversationMemory, DecisionMemory, ExecutionMemory, AgentMemory
from mobile_factory.agents.runtime import (
    AgentStatus, AgentRegistry, AgentLifecycleManager, AgentExecutor, AgentRuntime
)

__all__ = [
    # Protocol
    "AgentMessage",
    "AgentRequest",
    "AgentResponse",
    # Decision
    "Decision",
    "DecisionResult",
    "DecisionContext",
    "DecisionEvaluator",
    # Semantic Connector
    "SemanticKnowledgeProvider",
    "SemanticContextResolver",
    # Context
    "ProjectContext",
    "TaskContext",
    "AgentContext",
    "ExecutionContextBridge",
    # Memory
    "ConversationMemory",
    "DecisionMemory",
    "ExecutionMemory",
    "AgentMemory",
    # Runtime
    "AgentStatus",
    "AgentRegistry",
    "AgentLifecycleManager",
    "AgentExecutor",
    "AgentRuntime",
]
