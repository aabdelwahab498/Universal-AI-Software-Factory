import time
import uuid
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .message_bus import AgentMessageBus
from .agent_message import AgentMessage, MessageType

@dataclass
class Proposal:
    proposal_id: str
    proposer_agent_id: str
    topic: str
    solution_payload: Dict[str, Any]
    status: str = "OPEN"  # OPEN, CHALLENGED, ACCEPTED, REJECTED
    challenges: List[Dict[str, Any]] = field(default_factory=list)

class AgentNegotiator:
    """
    Facilitates proposal negotiation, challenging, alternative suggestions, and acceptance.
    """
    def __init__(self, message_bus: Optional[AgentMessageBus] = None):
        self.message_bus = message_bus or AgentMessageBus()
        self._proposals: Dict[str, Proposal] = {}

    def propose_solution(
        self,
        proposer_agent_id: str,
        topic: str,
        solution_payload: Dict[str, Any]
    ) -> Proposal:
        p_id = f"prop_{uuid.uuid4().hex[:8]}"
        proposal = Proposal(
            proposal_id=p_id,
            proposer_agent_id=proposer_agent_id,
            topic=topic,
            solution_payload=solution_payload
        )
        self._proposals[p_id] = proposal

        # Broadcast proposal via message bus
        self.message_bus.broadcast(AgentMessage(
            sender=proposer_agent_id,
            message_type=MessageType.REQUEST,
            payload={"proposal_id": p_id, "topic": topic, "solution": solution_payload}
        ))

        return proposal

    def challenge_decision(
        self,
        challenger_agent_id: str,
        proposal_id: str,
        reason: str,
        suggested_alternative: Optional[Dict[str, Any]] = None
    ) -> bool:
        proposal = self._proposals.get(proposal_id)
        if not proposal:
            return False

        proposal.status = "CHALLENGED"
        challenge_entry = {
            "challenger": challenger_agent_id,
            "reason": reason,
            "alternative": suggested_alternative,
            "timestamp": time.time()
        }
        proposal.challenges.append(challenge_entry)

        self.message_bus.send(AgentMessage(
            sender=challenger_agent_id,
            receiver=proposal.proposer_agent_id,
            message_type=MessageType.REJECTION,
            payload={"proposal_id": proposal_id, "reason": reason, "alternative": suggested_alternative}
        ))
        return True

    def accept_proposal(self, proposal_id: str) -> bool:
        proposal = self._proposals.get(proposal_id)
        if proposal:
            proposal.status = "ACCEPTED"
            return True
        return False
