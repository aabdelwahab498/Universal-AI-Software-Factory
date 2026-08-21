# factory-engineering/engineering_os/agent_runtime.py
"""Agent Runtime - Managed Agent lifecycle state machine and registry."""

from __future__ import annotations
import uuid
import time
from enum import Enum
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


class AgentState(Enum):
    CREATED = "CREATED"
    TRAINING = "TRAINING"
    READY = "READY"
    IDLE = "IDLE"
    BUSY = "BUSY"
    BLOCKED = "BLOCKED"
    REVIEWING = "REVIEWING"
    WAITING = "WAITING"
    ARCHIVED = "ARCHIVED"
    RETIRED = "RETIRED"


@dataclass
class ManagedAgent:
    agent_id: str
    name: str
    role: str
    department: str
    state: AgentState = AgentState.CREATED
    skills: List[str] = field(default_factory=list)
    capabilities: List[str] = field(default_factory=list)
    performance: float = 1.0
    confidence: float = 0.95
    quality_score: float = 0.98
    availability: float = 1.0
    budget_allocated: float = 1000.0
    budget_spent: float = 0.0
    priority: int = 1
    memory: Dict[str, Any] = field(default_factory=dict)
    history: List[Dict[str, Any]] = field(default_factory=list)
    current_work: Optional[Dict[str, Any]] = None
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def transition_to(self, new_state: AgentState, reason: str = "") -> None:
        old_state = self.state
        self.state = new_state
        self.updated_at = time.time()
        self.history.append({
            "timestamp": self.updated_at,
            "event": "state_transition",
            "from": old_state.value,
            "to": new_state.value,
            "reason": reason
        })

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "role": self.role,
            "department": self.department,
            "state": self.state.value,
            "skills": self.skills,
            "capabilities": self.capabilities,
            "performance": self.performance,
            "confidence": self.confidence,
            "quality_score": self.quality_score,
            "availability": self.availability,
            "budget_allocated": self.budget_allocated,
            "budget_spent": self.budget_spent,
            "priority": self.priority,
            "memory": self.memory,
            "history_count": len(self.history),
            "current_work": self.current_work,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }


class AgentRuntime:
    """Runtime OS service for managing autonomous AI agent entities."""

    def __init__(self) -> None:
        self._agents: Dict[str, ManagedAgent] = {}

    def create_agent(
        self,
        name: str,
        role: str,
        department: str,
        skills: Optional[List[str]] = None,
        capabilities: Optional[List[str]] = None,
        budget: float = 1000.0,
    ) -> ManagedAgent:
        agent_id = f"agent-{uuid.uuid4().hex[:12]}"
        agent = ManagedAgent(
            agent_id=agent_id,
            name=name,
            role=role,
            department=department,
            skills=skills or [],
            capabilities=capabilities or [],
            budget_allocated=budget,
            state=AgentState.CREATED
        )
        agent.transition_to(AgentState.READY, "Agent initialized and ready for work")
        self._agents[agent_id] = agent
        return agent

    def get_agent(self, agent_id: str) -> Optional[ManagedAgent]:
        return self._agents.get(agent_id)

    def list_agents(self, department: Optional[str] = None, state: Optional[AgentState] = None) -> List[ManagedAgent]:
        res = list(self._agents.values())
        if department:
            res = [a for a in res if a.department.lower() == department.lower()]
        if state:
            res = [a for a in res if a.state == state]
        return res

    def assign_work(self, agent_id: str, work_item: Dict[str, Any]) -> bool:
        agent = self.get_agent(agent_id)
        if not agent or agent.state not in (AgentState.READY, AgentState.IDLE):
            return False
        agent.current_work = work_item
        agent.transition_to(AgentState.BUSY, f"Assigned work item: {work_item.get('id', 'unknown')}")
        return True

    def complete_work(self, agent_id: str, result: Dict[str, Any], cost: float = 0.0) -> bool:
        agent = self.get_agent(agent_id)
        if not agent or agent.state != AgentState.BUSY:
            return False
        agent.budget_spent += cost
        agent.history.append({
            "timestamp": time.time(),
            "event": "work_completed",
            "work": agent.current_work,
            "result": result,
            "cost": cost
        })
        agent.current_work = None
        agent.transition_to(AgentState.IDLE, "Work completed successfully")
        return True

    def set_blocked(self, agent_id: str, reason: str) -> bool:
        agent = self.get_agent(agent_id)
        if not agent:
            return False
        agent.transition_to(AgentState.BLOCKED, reason)
        return True

    def retire_agent(self, agent_id: str) -> bool:
        agent = self.get_agent(agent_id)
        if not agent:
            return False
        agent.transition_to(AgentState.RETIRED, "Agent retired by OS runtime")
        return True
