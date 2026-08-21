"""
Mobile Factory Configuration Engine (v1.0.0)
Defines configuration structures and dictionary/file loading infrastructure.
"""

from __future__ import annotations
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.core.constants import (
    DEFAULT_FLUTTER_SDK_VERSION,
    DEFAULT_DART_SDK_VERSION,
    ARCH_CLEAN_ARCHITECTURE,
    STATE_RIVERPOD,
    MINIMUM_TEST_COVERAGE_THRESHOLD
)
from mobile_factory.core.exceptions import ConfigurationError


@dataclass
class FactoryConfiguration:
    """Configuration options governing Mobile Factory generation and validation behavior."""

    target_architecture: str = ARCH_CLEAN_ARCHITECTURE
    primary_state_management: str = STATE_RIVERPOD
    flutter_version_bound: str = DEFAULT_FLUTTER_SDK_VERSION
    dart_version_bound: str = DEFAULT_DART_SDK_VERSION
    target_platforms: List[str] = field(default_factory=lambda: ["android", "ios"])
    enforce_zero_stubs: bool = True
    minimum_coverage_threshold: float = MINIMUM_TEST_COVERAGE_THRESHOLD
    enable_security_audits: bool = True
    enable_dio_retrofit_clients: bool = True
    enable_gorouter_navigation: bool = True
    custom_options: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes configuration object to dictionary."""
        return asdict(self)


class ConfigurationLoader:
    """Loader engine for populating FactoryConfiguration objects from dictionaries or JSON files."""

    @staticmethod
    def from_dict(config_dict: Dict[str, Any]) -> FactoryConfiguration:
        """Instantiates FactoryConfiguration from a dictionary payload."""
        try:
            custom_options = config_dict.get("custom_options", {})
            filtered_args = {
                k: v for k, v in config_dict.items()
                if k in FactoryConfiguration.__dataclass_fields__ and k != "custom_options"
            }
            return FactoryConfiguration(**filtered_args, custom_options=custom_options)
        except Exception as e:
            raise ConfigurationError(f"Failed to parse FactoryConfiguration from dict: {e}") from e

    @classmethod
    def from_json_file(cls, file_path: Path) -> FactoryConfiguration:
        """Instantiates FactoryConfiguration from a JSON file."""
        if not file_path.exists():
            raise ConfigurationError(f"Configuration file not found: {file_path}")
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return cls.from_dict(data)
        except Exception as e:
            raise ConfigurationError(f"Failed to read configuration JSON file '{file_path}': {e}") from e
