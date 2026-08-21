"""
Agent Context System (v1.0.0)
Consolidates ProjectContext, TaskContext, and ExecutionContextBridge for AI Agent execution.
"""

from __future__ import annotations
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.core.context import ExecutionContext
from mobile_factory.agents.semantic_connector import SemanticKnowledgeProvider


@dataclass
class ProjectContext:
    """Represents high-level project metadata and workspace environment context."""
    project_name: str
    workspace_root: Optional[Path] = None
    target_architecture: str = "CLEAN_ARCHITECTURE"
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes project context to dictionary."""
        return {
            "project_name": self.project_name,
            "workspace_root": str(self.workspace_root) if self.workspace_root else None,
            "target_architecture": self.target_architecture,
            "metadata": self.metadata
        }


@dataclass
class TaskContext:
    """Represents specific task execution goal, parameters, and input payload."""
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    goal: str = ""
    parameters: Dict[str, Any] = field(default_factory=dict)
    inputs: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes task context to dictionary."""
        return {
            "task_id": self.task_id,
            "goal": self.goal,
            "parameters": self.parameters,
            "inputs": self.inputs
        }


@dataclass
class AgentContext:
    """Consolidated context supplied to an AI Agent during reasoning and task execution."""
    project_context: ProjectContext
    task_context: TaskContext
    knowledge_provider: Optional[SemanticKnowledgeProvider] = None
    execution_history: List[Dict[str, Any]] = field(default_factory=list)

    def record_step(self, step_name: str, result: Dict[str, Any]) -> None:
        """Records an agent reasoning step in the execution history."""
        self.execution_history.append({
            "step": step_name,
            "result": result
        })

    def to_dict(self) -> Dict[str, Any]:
        """Serializes agent context to dictionary."""
        return {
            "project_context": self.project_context.to_dict(),
            "task_context": self.task_context.to_dict(),
            "has_knowledge_provider": self.knowledge_provider is not None,
            "history_count": len(self.execution_history)
        }


class ExecutionContextBridge:
    """Bridge converting core ExecutionContext into AgentContext objects."""

    @staticmethod
    def bridge(
        exec_ctx: ExecutionContext,
        task_goal: str,
        knowledge_provider: Optional[SemanticKnowledgeProvider] = None
    ) -> AgentContext:
        """Constructs an AgentContext from an ExecutionContext session."""
        proj_ctx = ProjectContext(
            project_name=exec_ctx.metadata.get("project_name", "unnamed_project"),
            workspace_root=exec_ctx.workspace_root,
            target_architecture=exec_ctx.configuration.target_architecture,
            metadata=exec_ctx.metadata
        )
        task_ctx = TaskContext(goal=task_goal)

        return AgentContext(
            project_context=proj_ctx,
            task_context=task_ctx,
            knowledge_provider=knowledge_provider
        )
