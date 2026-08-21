"""
Synchronization Manager (v0.15.0)
Coordinates cluster-wide state synchronization, barrier syncs, and distributed commits.
"""

import time
import uuid
from typing import Dict, Any, List, Optional, Set


class SynchronizationManager:
    """
    Barrier and transaction synchronization coordinator for multi-node operations.
    """

    def __init__(self):
        self.barriers: Dict[str, Dict[str, Any]] = {}

    def create_barrier(self, barrier_name: str, expected_participants: List[str]) -> str:
        """Creates a cluster synchronization barrier."""
        barrier_id = f"BARRIER-{uuid.uuid4().hex[:6].upper()}"
        self.barriers[barrier_id] = {
            "barrier_id": barrier_id,
            "name": barrier_name,
            "expected_participants": set(expected_participants),
            "arrived_participants": set(),
            "released": False,
            "created_at": time.time()
        }
        return barrier_id

    def arrive_at_barrier(self, barrier_id: str, participant_node_id: str) -> bool:
        """Records node arrival at barrier and releases when all participants have arrived."""
        if barrier_id not in self.barriers:
            return False

        b = self.barriers[barrier_id]
        b["arrived_participants"].add(participant_node_id)
        if b["arrived_participants"] >= b["expected_participants"]:
            b["released"] = True
        return b["released"]

    def is_barrier_released(self, barrier_id: str) -> bool:
        """Checks if all participants have arrived at the barrier."""
        if barrier_id in self.barriers:
            return self.barriers[barrier_id]["released"]
        return False
