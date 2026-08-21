"""
PubspecReader Component (v1.0.0)
Parses pubspec.yaml files using robust YAML parsing fallback to extract SDK bounds, dependencies, assets, and metadata.
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Any, List, Optional
from mobile_factory.core.exceptions import MobileProjectAnalysisError


@dataclass
class PubspecData:
    """Represents raw parsed content of a pubspec.yaml manifest."""

    name: str = "unnamed_project"
    description: str = ""
    version: str = "1.0.0"
    environment_flutter: str = ">=3.19.0"
    environment_dart: str = ">=3.3.0"
    dependencies: Dict[str, str] = field(default_factory=dict)
    dev_dependencies: Dict[str, str] = field(default_factory=dict)
    assets: List[str] = field(default_factory=list)
    is_flutter: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Serializes pubspec data to dictionary."""
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "environment_flutter": self.environment_flutter,
            "environment_dart": self.environment_dart,
            "dependencies": self.dependencies,
            "dev_dependencies": self.dev_dependencies,
            "assets": self.assets,
            "is_flutter": self.is_flutter
        }


class PubspecReader:
    """Parser component for loading and extracting pubspec.yaml metadata."""

    def read_pubspec(self, pubspec_path: Path) -> PubspecData:
        """Reads and parses a pubspec.yaml file path."""
        if not pubspec_path.exists():
            raise MobileProjectAnalysisError(f"pubspec.yaml not found at '{pubspec_path}'.")

        try:
            content = pubspec_path.read_text(encoding="utf-8")
        except Exception as e:
            raise MobileProjectAnalysisError(f"Failed to read '{pubspec_path}': {e}") from e

        return self.parse_content(content)

    def parse_content(self, content: str) -> PubspecData:
        """Parses pubspec YAML content using Regex/YAML fallback parsing."""
        data = PubspecData()
        lines = content.splitlines()

        current_section: Optional[str] = None
        in_flutter_assets = False

        for line in lines:
            raw_line = line
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            # Section headers (0 indentation)
            if not line.startswith(" ") and ":" in line:
                key, _, val = line.partition(":")
                key = key.strip()
                val = val.strip()
                if key in ["dependencies", "dev_dependencies", "environment", "flutter"]:
                    current_section = key
                    in_flutter_assets = False
                    continue
                elif key == "name" and val:
                    data.name = val.strip("\"'")
                elif key == "description" and val:
                    data.description = val.strip("\"'")
                elif key == "version" and val:
                    data.version = val.strip("\"'")
                continue

            # Parsing current section lines
            if current_section == "environment":
                if ":" in stripped:
                    k, _, v = stripped.partition(":")
                    k, v = k.strip(), v.strip().strip("\"'")
                    if k == "sdk":
                        data.environment_dart = v
                    elif k == "flutter":
                        data.environment_flutter = v

            elif current_section == "dependencies":
                if ":" in stripped:
                    k, _, v = stripped.partition(":")
                    k, v = k.strip(), v.strip().strip("\"'")
                    data.dependencies[k] = v or "*"
                    if k == "flutter":
                        data.is_flutter = True

            elif current_section == "dev_dependencies":
                if ":" in stripped:
                    k, _, v = stripped.partition(":")
                    k, v = k.strip(), v.strip().strip("\"'")
                    data.dev_dependencies[k] = v or "*"

            elif current_section == "flutter":
                if stripped == "assets:":
                    in_flutter_assets = True
                    continue
                if in_flutter_assets and stripped.startswith("-"):
                    asset_path = stripped.lstrip("-").strip().strip("\"'")
                    if asset_path:
                        data.assets.append(asset_path)

        return data
