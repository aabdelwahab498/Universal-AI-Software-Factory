from typing import Dict, Any, Optional
from .base_plugin import BasePluginSDK

class BaseWorkflowPlugin(BasePluginSDK):
    """SDK Base Class for custom workflow step plugins."""
    async def execute(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": "COMPLETED",
            "plugin_id": self.plugin_id,
            "workflow_step": self.config.get("step_name", "custom_step"),
            "result": f"Executed workflow plugin step action '{action}'",
            "payload": payload
        }
