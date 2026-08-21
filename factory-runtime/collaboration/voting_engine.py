from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from .role_manager import RoleManager, AgentRole

class VotingStrategy(str, Enum):
    MAJORITY_VOTE = "MAJORITY_VOTE"
    WEIGHTED_VOTE = "WEIGHTED_VOTE"
    EXPERT_PRIORITY = "EXPERT_PRIORITY"
    ARCHITECT_OVERRIDE = "ARCHITECT_OVERRIDE"

@dataclass
class VoteResult:
    winning_option: str
    confidence: float
    vote_counts: Dict[str, float]
    total_votes: int

class VotingEngine:
    """
    Tallies votes based on majority, weighted authority, expert priority, or architect override.
    """
    def __init__(self, role_manager: Optional[RoleManager] = None):
        self.role_manager = role_manager or RoleManager()

    def tally_votes(
        self,
        votes: Dict[str, str],  # agent_id -> chosen_option
        strategy: VotingStrategy = VotingStrategy.MAJORITY_VOTE,
        architect_agent_id: Optional[str] = None
    ) -> VoteResult:
        if not votes:
            return VoteResult(winning_option="NONE", confidence=0.0, vote_counts={}, total_votes=0)

        # Strategy 1: Architect Override
        if strategy == VotingStrategy.ARCHITECT_OVERRIDE and architect_agent_id and architect_agent_id in votes:
            arch_choice = votes[architect_agent_id]
            return VoteResult(winning_option=arch_choice, confidence=1.0, vote_counts={arch_choice: 1.0}, total_votes=len(votes))

        counts: Dict[str, float] = {}

        for agent_id, option in votes.items():
            weight = 1.0
            if strategy == VotingStrategy.WEIGHTED_VOTE:
                weight = float(self.role_manager.get_max_authority(agent_id))
            elif strategy == VotingStrategy.EXPERT_PRIORITY:
                roles = self.role_manager.get_roles(agent_id)
                if AgentRole.ARCHITECT in roles or AgentRole.SECURITY_AUDITOR in roles:
                    weight = 3.0

            counts[option] = counts.get(option, 0.0) + weight

        sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        winner = sorted_counts[0][0]
        total_weight = sum(counts.values()) or 1.0
        confidence = round(sorted_counts[0][1] / total_weight, 2)

        return VoteResult(
            winning_option=winner,
            confidence=confidence,
            vote_counts=counts,
            total_votes=len(votes)
        )
