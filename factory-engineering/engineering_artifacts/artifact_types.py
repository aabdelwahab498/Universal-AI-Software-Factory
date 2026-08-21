# engineering_artifacts/artifact_types.py
"""Definitions of supported artifact types for the Autonomous Engineering Engine.

The list is extensible; new types can be added without modifying core logic by
importing this module and extending the ``ArtifactType`` enum.
"""

from enum import Enum, auto


class ArtifactType(Enum):
    PRODUCT_SPEC = auto()
    PRD = auto()
    USER_STORY = auto()
    ARCHITECTURE = auto()
    ADR = auto()
    DATABASE_SCHEMA = auto()
    API_SPEC = auto()
    BACKEND_CODE = auto()
    FRONTEND_CODE = auto()
    AI_WORKFLOW = auto()
    TEST_SUITE = auto()
    SECURITY_REPORT = auto()
    DEPLOYMENT_CONFIG = auto()
    IMPROVEMENT_PLAN = auto()
    # Additional types can be added by downstream extensions.
