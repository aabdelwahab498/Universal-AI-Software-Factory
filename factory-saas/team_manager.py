"""
Team Manager (v0.17.0)
Organization team creation, member assignments, and project team scoping.
"""

from typing import Dict, Any, List, Optional
import time
import uuid


class TeamManager:
    """
    Manages team creation and member groupings.
    """

    def __init__(self):
        self.teams: Dict[str, Dict[str, Any]] = {}

    def create_team(self, team_name: str, org_id: str) -> Dict[str, Any]:
        """Creates a new team."""
        team_id = f"TEAM-{uuid.uuid4().hex[:6].upper()}"
        record = {
            "team_id": team_id,
            "team_name": team_name,
            "org_id": org_id,
            "members": [],
            "created_at": time.time()
        }
        self.teams[team_id] = record
        return record

    def add_member_to_team(self, team_id: str, user_email: str) -> bool:
        """Adds a user to a team."""
        if team_id in self.teams:
            members = self.teams[team_id]["members"]
            if user_email not in members:
                members.append(user_email)
            return True
        return False
