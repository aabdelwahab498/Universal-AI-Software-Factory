"""
Plugin Marketplace (v0.17.0)
Plugin extensions store and installation registry.
"""

from typing import Dict, Any, List, Optional
try:
    from .marketplace_manager import MarketplaceManager
except ImportError:
    from marketplace_manager import MarketplaceManager


class PluginMarketplace:
    """
    Sub-marketplace specialized for Factory Runtime Plugins (v0.7).
    """

    def __init__(self, marketplace_manager: Optional[MarketplaceManager] = None):
        self.marketplace_manager: MarketplaceManager = marketplace_manager or MarketplaceManager()

    def publish_plugin(self, plugin_name: str, author: str, description: str) -> Dict[str, Any]:
        """Publishes a plugin to the marketplace."""
        return self.marketplace_manager.publish_item(
            name=plugin_name,
            category="PLUGIN",
            publisher=author,
            description=description
        )

    def list_plugins(self) -> List[Dict[str, Any]]:
        """Returns all published plugins."""
        return self.marketplace_manager.list_items(category="PLUGIN")
