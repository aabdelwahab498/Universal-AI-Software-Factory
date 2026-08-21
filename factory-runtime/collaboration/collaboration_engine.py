import time
import asyncio
from pathlib import Path
from typing import Dict, Any, List, Optional

from events.event_bus import (
    EventBus,
    AgentJoinedTeam,
    AgentLeftTeam,
    MessageSent,
    MessageReceived,
    NegotiationStarted,
    ConsensusReached,
    ConflictDetected,
    ConflictResolved,
    ReviewCompleted,
    TeamCompleted
)

from .agent_message import AgentMessage, MessageType, MessagePriority
from .message_bus import AgentMessageBus
from .conversation_manager import ConversationManager
from .role_manager import RoleManager, AgentRole
from .team_manager import TeamManager, AgentTeam
from .agent_presence import AgentPresence, PresenceState
from .heartbeat_manager import HeartbeatManager
from .protocol_manager import ProtocolManager
from .task_delegator import TaskDelegator, DelegatedSubtask
from .agent_negotiator import AgentNegotiator, Proposal
from .voting_engine import VotingEngine, VotingStrategy
from .consensus_engine import ConsensusEngine, Decision
from .conflict_resolver import ConflictResolver, ConflictResolution
from .review_engine import ReviewEngine, ReviewTicket
from .collaboration_memory import CollaborationMemory
from .agent_coordinator import AgentCoordinator

class CollaborationEngine:
    """
    Master Gateway & Facade for the Multi-Agent Collaboration Engine (Runtime v0.9.0).
    Orchestrates agent teams, peer messaging, task delegation, proposals, consensus voting,
    conflict resolution, code reviews, health heartbeats, presence, and event bus telemetry.
    """
    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        workspace_root: Optional[Path] = None
    ):
        self.workspace_root = workspace_root or Path(__file__).resolve().parent.parent.parent
        self.event_bus = event_bus or EventBus()

        self.message_bus = AgentMessageBus()
        self.conversation_manager = ConversationManager()
        self.role_manager = RoleManager()
        self.team_manager = TeamManager(role_manager=self.role_manager)
        self.presence = AgentPresence()
        self.heartbeat_manager = HeartbeatManager(presence=self.presence)
        self.protocol_manager = ProtocolManager()
        self.task_delegator = TaskDelegator(team_manager=self.team_manager)
        self.negotiator = AgentNegotiator(message_bus=self.message_bus)
        self.voting_engine = VotingEngine(role_manager=self.role_manager)
        self.consensus_engine = ConsensusEngine(voting_engine=self.voting_engine)
        self.conflict_resolver = ConflictResolver(role_manager=self.role_manager)
        self.review_engine = ReviewEngine()
        self.collaboration_memory = CollaborationMemory()
        self.coordinator = AgentCoordinator()

    def send_agent_message(self, message: AgentMessage) -> bool:
        if not self.protocol_manager.validate_message(message):
            return False
        delivered = self.message_bus.send(message)
        self.conversation_manager.add_message(message)
        self.event_bus.publish_sync(MessageSent(payload={"message_id": message.id, "sender": message.sender}))
        return delivered

    def create_team(self, team_id: str, name: str) -> AgentTeam:
        team = self.team_manager.create_team(team_id, name)
        return team

    def add_agent_to_team(self, team_id: str, agent_id: str, roles: List[AgentRole]) -> bool:
        added = self.team_manager.add_agent(team_id, agent_id, roles)
        if added:
            self.presence.update_presence(agent_id, PresenceState.ONLINE)
            self.event_bus.publish_sync(AgentJoinedTeam(payload={"team_id": team_id, "agent_id": agent_id}))
        return added

    def delegate_team_task(self, parent_task_id: str, team_id: str, description: str) -> List[DelegatedSubtask]:
        subtasks = self.task_delegator.delegate_task(parent_task_id, team_id, description)
        return subtasks

    def propose_solution(self, proposer_id: str, topic: str, solution: Dict[str, Any]) -> Proposal:
        self.event_bus.publish_sync(NegotiationStarted(payload={"proposer": proposer_id, "topic": topic}))
        return self.negotiator.propose_solution(proposer_id, topic, solution)

    def reach_team_consensus(
        self,
        decision_id: str,
        topic: str,
        votes: Dict[str, str],
        strategy: VotingStrategy = VotingStrategy.MAJORITY_VOTE
    ) -> Decision:
        dec = self.consensus_engine.reach_consensus(decision_id, topic, votes, strategy=strategy)
        self.event_bus.publish_sync(ConsensusReached(payload={"decision_id": decision_id, "winner": dec.winning_option}))
        return dec

    def resolve_team_conflict(self, conflict_type: str, proposals: Dict[str, Dict[str, Any]]) -> ConflictResolution:
        self.event_bus.publish_sync(ConflictDetected(payload={"conflict_type": conflict_type}))
        res = self.conflict_resolver.resolve_conflict(conflict_type, proposals)
        self.event_bus.publish_sync(ConflictResolved(payload={"conflict_type": conflict_type, "resolved_by": res.resolved_by}))
        return res

    def submit_and_review_artifact(
        self,
        artifact_name: str,
        author_id: str,
        content: Dict[str, Any],
        reviewer_id: str,
        approved: bool,
        comments: str,
        review_type: str = "qa"
    ) -> ReviewTicket:
        ticket = self.review_engine.submit_for_review(artifact_name, author_id, content)
        updated = self.review_engine.add_review(ticket.ticket_id, reviewer_id, approved, comments, review_type)
        self.event_bus.publish_sync(ReviewCompleted(payload={"ticket_id": ticket.ticket_id, "status": updated.status}))
        return updated

    def ping_agent_heartbeat(self, agent_id: str) -> None:
        self.heartbeat_manager.record_ping(agent_id)
        self.heartbeat_manager.record_pong(agent_id)
