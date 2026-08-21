from enum import Enum
from typing import Dict, Any, List, Optional
from .agent_message import AgentMessage, MessageType

class CollaborationProtocol(str, Enum):
    DIRECT_REQUEST = "DIRECT_REQUEST"
    PEER_REVIEW = "PEER_REVIEW"
    PROPOSAL_NEGOTIATION = "PROPOSAL_NEGOTIATION"
    CONSENSUS_VOTE = "CONSENSUS_VOTE"
    CONFLICT_ESCALATION = "CONFLICT_ESCALATION"

class ProtocolManager:
    """
    Validates collaboration protocols, message sequence rules, and type transitions.
    """
    ALLOWED_TYPE_TRANSITIONS = {
        MessageType.REQUEST: {MessageType.RESPONSE, MessageType.REJECTION, MessageType.ESCALATION},
        MessageType.COMMAND: {MessageType.RESPONSE, MessageType.EVENT, MessageType.ESCALATION},
        MessageType.REVIEW: {MessageType.APPROVAL, MessageType.REJECTION, MessageType.REQUEST},
        MessageType.APPROVAL: set(),
        MessageType.REJECTION: {MessageType.REQUEST, MessageType.ESCALATION},
        MessageType.ESCALATION: {MessageType.COMMAND, MessageType.RESPONSE}
    }

    def validate_message(self, message: AgentMessage, previous_message: Optional[AgentMessage] = None) -> bool:
        if not message.sender or not message.receiver:
            return False

        if previous_message:
            allowed_next = self.ALLOWED_TYPE_TRANSITIONS.get(previous_message.message_type, set())
            if allowed_next and message.message_type not in allowed_next:
                return False

        return True
