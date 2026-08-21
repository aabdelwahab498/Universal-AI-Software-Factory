import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional

try:
    import yaml
except ImportError:
    yaml = None

@dataclass
class PluginManifest:
    id: str
    name: str
    version: str = "1.0.0"
    author: str = "Factory Developer"
    description: str = ""
    license: str = "MIT"
    dependencies: Dict[str, str] = field(default_factory=dict)
    runtime_version: str = ">=0.7.0"
    factory_version: str = ">=0.1.0"
    entrypoint: str = "plugin.py"
    permissions: List[str] = field(default_factory=lambda: ["projects/*", "artifacts/*"])
    capabilities: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    manifest_path: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any], manifest_path: Optional[str] = None) -> "PluginManifest":
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            version=data.get("version", "1.0.0"),
            author=data.get("author", "Factory Developer"),
            description=data.get("description", ""),
            license=data.get("license", "MIT"),
            dependencies=data.get("dependencies", {}),
            runtime_version=data.get("runtime_version", ">=0.7.0"),
            factory_version=data.get("factory_version", ">=0.1.0"),
            entrypoint=data.get("entrypoint", "plugin.py"),
            permissions=data.get("permissions", ["projects/*", "artifacts/*"]),
            capabilities=data.get("capabilities", []),
            tags=data.get("tags", []),
            manifest_path=manifest_path
        )

    @classmethod
    def load_from_file(cls, file_path: Path) -> "PluginManifest":
        if not file_path.exists():
            raise FileNotFoundError(f"Plugin manifest file not found: {file_path}")

        content = file_path.read_text(encoding="utf-8")
        if file_path.suffix in [".yaml", ".yml"]:
            if yaml:
                data = yaml.safe_load(content) or {}
            else:
                data = json.loads(content)
        else:
            data = json.loads(content)

        return cls.from_dict(data, str(file_path))
