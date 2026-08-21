# factory-corporation/corporate_api/corporate_api.py
"""Corporate API Gateway - External REST/Python APIs for Corporation, Portfolio, Economy & Simulation."""

from __future__ import annotations
from typing import Dict, List, Any, Optional


class CorporateAPI:
    """Unified API Gateway exposing administrative interfaces across the AI Corporation."""

    def __init__(self, kernel_ref: Any) -> None:
        self.kernel = kernel_ref

    def get_corporation_status(self) -> Dict[str, Any]:
        return self.kernel.get_corporate_dashboard()

    def get_portfolio(self) -> Dict[str, Any]:
        assets = self.kernel.portfolio.list_portfolio_by_type()
        return {
            "total_assets": len(assets),
            "assets": [{"name": a.asset_name, "type": a.asset_type, "owner": a.company_owner} for a in assets]
        }

    def query_knowledge(self, query: str) -> Dict[str, Any]:
        records = self.kernel.brain.query_brain(query)
        return {
            "query": query,
            "match_count": len(records),
            "records": [{"domain": r.knowledge_domain, "title": r.title} for r in records]
        }

    def get_financial_forecast(self, active_companies: int = 1) -> Dict[str, Any]:
        forecast = self.kernel.economy.calculate_corporate_financials(active_companies_count=active_companies)
        return forecast.to_dict()
