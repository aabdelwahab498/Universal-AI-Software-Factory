import time
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .voting_engine import VotingEngine, VotingStrategy

@dataclass
class Decision:
    decision_id: str
    topic: str
    winning_option: str
    confidence: float
    participants: List[str]
    reasoning: str
    timestamp: float = field(default_factory=time.time)

class ConsensusEngine:
    """
    Coordinates multi-agent consensus building and records decisions.
    """
    def __init__(self, voting_engine: Optional[VotingEngine] = None):
        self.voting_engine = voting_engine or VotingEngine()
        self._decisions: List[Decision] = []

    def reach_consensus(
        self,
        decision_id: str,
        topic: str,
        votes: Dict[str, str],
        strategy: VotingStrategy = VotingStrategy.MAJORITY_VOTE,
        reasoning: str = "Consensus reached via multi-agent voting."
    ) -> Decision:
        res = self.voting_engine.tally_votes(votes, strategy=strategy)
        dec = Decision(
            decision_id=decision_id,
            topic=topic,
            winning_option=res.winning_option,
            confidence=res.confidence,
            participants=list(votes.keys()),
            reasoning=reasoning
        )
        self._decisions.append(dec)
        return dec
