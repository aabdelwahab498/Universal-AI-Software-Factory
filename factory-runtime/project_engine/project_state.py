from enum import Enum
from typing import Set

class ProjectState(str, Enum):
    CREATED = "CREATED"
    ANALYZING = "ANALYZING"
    PLANNING = "PLANNING"
    ARCHITECTING = "ARCHITECTING"
    BUILDING = "BUILDING"
    TESTING = "TESTING"
    REVIEWING = "REVIEWING"
    RELEASING = "RELEASING"
    DEPLOYED = "DEPLOYED"
    ARCHIVED = "ARCHIVED"

class ProjectStateValidator:
    """
    Validates legal state transitions in the project lifecycle.
    """
    VALID_TRANSITIONS = {
        ProjectState.CREATED: {ProjectState.ANALYZING, ProjectState.ARCHIVED},
        ProjectState.ANALYZING: {ProjectState.PLANNING, ProjectState.ARCHIVED},
        ProjectState.PLANNING: {ProjectState.ARCHITECTING, ProjectState.ANALYZING, ProjectState.ARCHIVED},
        ProjectState.ARCHITECTING: {ProjectState.BUILDING, ProjectState.PLANNING, ProjectState.ARCHIVED},
        ProjectState.BUILDING: {ProjectState.TESTING, ProjectState.BUILDING, ProjectState.ARCHIVED},
        ProjectState.TESTING: {ProjectState.REVIEWING, ProjectState.BUILDING, ProjectState.ARCHIVED},
        ProjectState.REVIEWING: {ProjectState.RELEASING, ProjectState.BUILDING, ProjectState.ARCHIVED},
        ProjectState.RELEASING: {ProjectState.DEPLOYED, ProjectState.REVIEWING, ProjectState.ARCHIVED},
        ProjectState.DEPLOYED: {ProjectState.BUILDING, ProjectState.ARCHIVED},
        ProjectState.ARCHIVED: {ProjectState.CREATED}
    }

    @classmethod
    def can_transition(cls, current_state: ProjectState, target_state: ProjectState) -> bool:
        allowed = cls.VALID_TRANSITIONS.get(current_state, set())
        return target_state in allowed
