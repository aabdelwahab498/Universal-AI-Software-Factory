from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, Any, List, Callable, Optional, Set

class ExtensionPointType(str, Enum):
    COMMAND = "COMMAND"
    AGENT = "AGENT"
    PROVIDER = "PROVIDER"
    EVENT = "EVENT"
    HOOK = "HOOK"
    TEMPLATE = "TEMPLATE"
    MENU = "MENU"
    UI_COMPONENT = "UI_COMPONENT"
    WORKFLOW_STEP = "WORKFLOW_STEP"
    VALIDATOR = "VALIDATOR"
    SCHEDULER = "SCHEDULER"

@dataclass
class ExtensionItem:
    plugin_id: str
    extension_type: ExtensionPointType
    name: str
    handler: Any
    metadata: Dict[str, Any] = field(default_factory=dict)

class ExtensionPointRegistry:
    def __init__(self):
        self._extensions: Dict[ExtensionPointType, Dict[str, ExtensionItem]] = {
            ep_type: {} for ep_type in ExtensionPointType
        }

    def register_extension(
        self,
        plugin_id: str,
        extension_type: ExtensionPointType,
        name: str,
        handler: Any,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        item = ExtensionItem(
            plugin_id=plugin_id,
            extension_type=extension_type,
            name=name,
            handler=handler,
            metadata=metadata or {}
        )
        self._extensions[extension_type][name] = item

    def unregister_plugin_extensions(self, plugin_id: str) -> None:
        for ep_type in ExtensionPointType:
            keys_to_remove = [k for k, item in self._extensions[ep_type].items() if item.plugin_id == plugin_id]
            for k in keys_to_remove:
                self._extensions[ep_type].pop(k, None)

    def get_extensions(self, extension_type: ExtensionPointType) -> List[ExtensionItem]:
        return list(self._extensions[extension_type].values())

    def get_extension(self, extension_type: ExtensionPointType, name: str) -> Optional[ExtensionItem]:
        return self._extensions[extension_type].get(name)
