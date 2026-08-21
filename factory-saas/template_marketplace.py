"""
Template Marketplace (v0.17.0)
Software project template store.
"""

from typing import Dict, Any, List, Optional
try:
    from .marketplace_manager import MarketplaceManager
except ImportError:
    from marketplace_manager import MarketplaceManager


class TemplateMarketplace:
    """
    Sub-marketplace specialized for project templates.
    """

    def __init__(self, marketplace_manager: Optional[MarketplaceManager] = None):
        self.marketplace_manager: MarketplaceManager = marketplace_manager or MarketplaceManager()

    def publish_template(self, template_name: str, author: str, description: str) -> Dict[str, Any]:
        """Publishes a project template to the marketplace."""
        return self.marketplace_manager.publish_item(
            name=template_name,
            category="TEMPLATE",
            publisher=author,
            description=description
        )

    def list_templates(self) -> List[Dict[str, Any]]:
        """Returns all published templates."""
        return self.marketplace_manager.list_items(category="TEMPLATE")
