"""
Agent Marketplace (v0.17.0)
Custom AI agent store publishing and installation controller.
"""

from typing import Dict, Any, List, Optional
try:
    from .marketplace_manager import MarketplaceManager
except ImportError:
    from marketplace_manager import MarketplaceManager


class AgentMarketplace:
    """
    Sub-marketplace specialized for AI Agents (v0.5).
    """

    def __init__(self, marketplace_manager: Optional[MarketplaceManager] = None):
        self.marketplace_manager: MarketplaceManager = marketplace_manager or MarketplaceManager()

    def publish_agent(self, agent_name: str, author: str, description: str) -> Dict[str, Any]:
        """Publishes a custom AI agent specification to the marketplace."""
        return self.marketplace_manager.publish_item(
            name=agent_name,
            category="AGENT",
            publisher=author,
            description=description
        )

    def list_agents(self) -> List[Dict[str, Any]]:
        """Returns all published custom AI agents."""
        return self.marketplace_manager.list_items(category="AGENT")
