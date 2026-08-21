# factory-engineering/engineering_os/marketplace.py
"""Asset Marketplace - Publishable assets, knowledge packs, workflows, and template registry preparing v0.24."""

from __future__ import annotations
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class MarketplaceAsset:
    asset_id: str
    asset_type: str  # Organization, Department, Agent, Workflow, Template, KnowledgePack
    title: str
    description: str
    author: str
    version: str = "1.0.0"
    tags: List[str] = field(default_factory=list)


class AssetMarketplace:
    """Registry for sharing and publishing AI software engineering templates and assets."""

    def __init__(self) -> None:
        self._assets: Dict[str, MarketplaceAsset] = {}

    def publish_asset(
        self,
        asset_type: str,
        title: str,
        description: str,
        author: str = "Engineering OS Core",
        version: str = "1.0.0",
        tags: Optional[List[str]] = None
    ) -> MarketplaceAsset:
        asset_id = f"asset-{asset_type.lower()}-{len(self._assets)+1}"
        asset = MarketplaceAsset(
            asset_id=asset_id,
            asset_type=asset_type,
            title=title,
            description=description,
            author=author,
            version=version,
            tags=tags or []
        )
        self._assets[asset_id] = asset
        return asset

    def search_assets(self, query: str, asset_type: Optional[str] = None) -> List[MarketplaceAsset]:
        q_lower = query.lower()
        res: List[MarketplaceAsset] = []
        for asset in self._assets.values():
            if asset_type and asset.asset_type.lower() != asset_type.lower():
                continue
            if q_lower in asset.title.lower() or q_lower in asset.description.lower() or any(q_lower in t.lower() for t in asset.tags):
                res.append(asset)
        return res
