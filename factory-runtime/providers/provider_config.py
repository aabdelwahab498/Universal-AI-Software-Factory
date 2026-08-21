import os
import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional

try:
    import yaml
except ImportError:
    yaml = None

@dataclass
class ProviderConfig:
    provider_id: str
    driver_type: str = "mock"
    api_key: Optional[str] = None
    endpoint: Optional[str] = None
    models: List[str] = field(default_factory=lambda: ["*"])
    timeout: float = 30.0
    retries: int = 3
    priority: int = 50
    capabilities: List[str] = field(default_factory=lambda: ["chat", "completion", "embeddings"])
    limits: Dict[str, Any] = field(default_factory=lambda: {"max_tokens": 4096, "rpm": 60})
    env_vars: Dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        # Resolve env variables if present
        if self.api_key and self.api_key.startswith("${") and self.api_key.endswith("}"):
            var_name = self.api_key[2:-1]
            self.api_key = os.getenv(var_name, "")
        if self.endpoint and self.endpoint.startswith("${") and self.endpoint.endswith("}"):
            var_name = self.endpoint[2:-1]
            self.endpoint = os.getenv(var_name, "")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProviderConfig":
        return cls(
            provider_id=data.get("provider_id", "mock"),
            driver_type=data.get("driver_type", "mock"),
            api_key=data.get("api_key"),
            endpoint=data.get("endpoint"),
            models=data.get("models", ["*"]),
            timeout=data.get("timeout", 30.0),
            retries=data.get("retries", 3),
            priority=data.get("priority", 50),
            capabilities=data.get("capabilities", ["chat", "completion", "embeddings"]),
            limits=data.get("limits", {"max_tokens": 4096, "rpm": 60}),
            env_vars=data.get("env_vars", {})
        )

    @classmethod
    def from_yaml(cls, yaml_path: Path) -> List["ProviderConfig"]:
        if not yaml_path.exists():
            return []
        content = yaml_path.read_text(encoding="utf-8")
        if yaml:
            data = yaml.safe_load(content) or {}
        else:
            try:
                data = json.loads(content)
            except Exception:
                data = {}
        configs = []
        providers_list = data.get("providers", [])
        for item in providers_list:
            configs.append(cls.from_dict(item))
        return configs
