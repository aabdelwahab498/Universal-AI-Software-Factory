# factory-corporation/corporate_portfolio/portfolio_manager.py
"""Corporate Portfolio Manager - Products, Programs, Assets, Plugins, SDKs, and Templates."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class PortfolioAsset:
    asset_id: str
    asset_name: str
    asset_type: str  # PRODUCT, PROGRAM, SDK, PLUGIN, TEMPLATE, WORKFLOW
    company_owner: str
    status: str = "ACTIVE"
    version: str = "1.0.0"


class CorporatePortfolio:
    """Manages corporate product portfolios, SDKs, plugin assets, and program roadmaps."""

    def __init__(self) -> None:
        self._assets: Dict[str, PortfolioAsset] = {}
        self._seed_portfolio()

    def _seed_portfolio(self) -> None:
        defaults = [
            ("Mishkat Mobile & Web App", "PRODUCT", "Mishkat AI Corp", "1.0.0"),
            ("Universal Software Factory SDK", "SDK", "Enterprise SaaS Labs", "0.20.3"),
            ("Kubernetes Deploy Workflow Template", "WORKFLOW", "Enterprise SaaS Labs", "2.0.0"),
            ("DAST Security Audit Plugin", "PLUGIN", "Enterprise SaaS Labs", "1.5.0")
        ]
        for name, atype, owner, ver in defaults:
            self.register_asset(name, atype, owner, ver)

    def register_asset(self, asset_name: str, asset_type: str, company_owner: str, version: str = "1.0.0") -> PortfolioAsset:
        asset_id = f"passet-{uuid.uuid4().hex[:8]}"
        asset = PortfolioAsset(
            asset_id=asset_id,
            asset_name=asset_name,
            asset_type=asset_type,
            company_owner=company_owner,
            version=version
        )
        self._assets[asset_id] = asset
        return asset

    def list_portfolio_by_type(self, asset_type: Optional[str] = None) -> List[PortfolioAsset]:
        if not asset_type:
            return list(self._assets.values())
        return [a for a in self._assets.values() if a.asset_type.upper() == asset_type.upper()]
