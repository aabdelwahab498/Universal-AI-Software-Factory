from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, Optional

class EnvironmentType(str, Enum):
    DEVELOPMENT = "dev"
    STAGING = "staging"
    PRODUCTION = "prod"
    TEST = "test"

class EnvironmentManager:
    """
    Manages active runtime environment context and deployment targets.
    """
    def __init__(self, current_env: EnvironmentType = EnvironmentType.DEVELOPMENT):
        self._current_env = current_env

    @property
    def current_environment(self) -> EnvironmentType:
        return self._current_env

    def set_environment(self, env: EnvironmentType):
        self._current_env = env

    def is_production(self) -> bool:
        return self._current_env == EnvironmentType.PRODUCTION
