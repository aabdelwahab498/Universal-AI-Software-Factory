"""
Multi-Agent Collaboration & Distributed Intelligence Engine Package for Universal AI Software Factory.
"""
from .agent_message import AgentMessage, MessageType, MessagePriority
from .message_bus import AgentMessageBus
from .conversation_manager import ConversationThread, ConversationManager
from .role_manager import AgentRole, RoleDefinition, RoleManager
from .team_manager import AgentTeam, TeamManager
from .agent_presence import PresenceState, AgentPresenceRecord, AgentPresence
from .heartbeat_manager import HeartbeatStatus, HeartbeatManager
from .protocol_manager import CollaborationProtocol, ProtocolManager
from .task_delegator import DelegatedSubtask, TaskDelegator
from .agent_negotiator import Proposal, AgentNegotiator
from .voting_engine import VotingStrategy, VoteResult, VotingEngine
from .consensus_engine import Decision, ConsensusEngine
from .conflict_resolver import ConflictResolution, ConflictResolver
from .review_engine import ReviewTicket, ReviewEngine
from .collaboration_memory import CollaborationRecord, CollaborationMemory
from .agent_coordinator import CoordinationStep, AgentCoordinator
from .collaboration_engine import CollaborationEngine

__all__ = [
    "AgentMessage",
    "MessageType",
    "MessagePriority",
    "AgentMessageBus",
    "ConversationThread",
    "ConversationManager",
    "AgentRole",
    "RoleDefinition",
    "RoleManager",
    "AgentTeam",
    "TeamManager",
    "PresenceState",
    "AgentPresenceRecord",
    "AgentPresence",
    "HeartbeatStatus",
    "HeartbeatManager",
    "CollaborationProtocol",
    "ProtocolManager",
    "DelegatedSubtask",
    "TaskDelegator",
    "Proposal",
    "AgentNegotiator",
    "VotingStrategy",
    "VoteResult",
    "VotingEngine",
    "Decision",
    "ConsensusEngine",
    "ConflictResolution",
    "ConflictResolver",
    "ReviewTicket",
    "ReviewEngine",
    "CollaborationRecord",
    "CollaborationMemory",
    "CoordinationStep",
    "AgentCoordinator",
    "CollaborationEngine"
]
