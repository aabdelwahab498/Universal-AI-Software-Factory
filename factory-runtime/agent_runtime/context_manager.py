import uuid
import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional

@dataclass
class AgentContext:
    agent_id: str
    execution_context: Dict[str, Any] = field(default_factory=dict)
    memory_references: List[str] = field(default_factory=list)
    project_id: str = "default_project"
    workflow_id: str = "default_workflow"
    current_task: Dict[str, Any] = field(default_factory=dict)
    shared_context: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    conversation_state: List[Dict[str, Any]] = field(default_factory=list)
    updated_at: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentContext":
        return cls(
            agent_id=data.get("agent_id", ""),
            execution_context=data.get("execution_context", {}),
            memory_references=data.get("memory_references", []),
            project_id=data.get("project_id", "default_project"),
            workflow_id=data.get("workflow_id", "default_workflow"),
            current_task=data.get("current_task", {}),
            shared_context=data.get("shared_context", {}),
            metadata=data.get("metadata", {}),
            conversation_state=data.get("conversation_state", []),
            updated_at=data.get("updated_at", datetime.datetime.now(datetime.timezone.utc).isoformat())
        )


class ContextManager:
    """
    Manages isolated memory contexts for every agent.
    Ensures zero cross-agent context mutation or shared global state.
    """
    def __init__(self):
        self._contexts: Dict[str, AgentContext] = {}

    def get_or_create_context(self, agent_id: str, project_id: str = "default_project") -> AgentContext:
        if agent_id not in self._contexts:
            self._contexts[agent_id] = AgentContext(agent_id=agent_id, project_id=project_id)
        return self._contexts[agent_id]

    def update_context(self, agent_id: str, updates: Dict[str, Any]) -> AgentContext:
        ctx = self.get_or_create_context(agent_id)
        if "current_task" in updates:
            ctx.current_task = updates["current_task"]
        if "project_id" in updates:
            ctx.project_id = updates["project_id"]
        if "workflow_id" in updates:
            ctx.workflow_id = updates["workflow_id"]
        if "metadata" in updates:
            ctx.metadata.update(updates["metadata"])
        if "shared_context" in updates:
            ctx.shared_context.update(updates["shared_context"])

        ctx.updated_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        return ctx

    def append_conversation(self, agent_id: str, role: str, content: str) -> None:
        ctx = self.get_or_create_context(agent_id)
        ctx.conversation_state.append({
            "role": role,
            "content": content,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        })

    def clear_context(self, agent_id: str) -> None:
        self._contexts.pop(agent_id, None)

    def export_context_summary(self, agent_id: str) -> Dict[str, Any]:
        ctx = self.get_or_create_context(agent_id)
        return ctx.to_dict()
