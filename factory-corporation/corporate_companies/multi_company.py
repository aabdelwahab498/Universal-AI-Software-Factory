# factory-corporation/corporate_companies/multi_company.py
"""Multi-Company Engine - Multi-tenant Corporate Entity Manager for AI Products, SaaS, EdTech & Gaming."""

from __future__ import annotations
import uuid
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class CorporateEntity:
    company_id: str
    name: str
    industry_domain: str  # AI Products, EdTech, MedTech, Gaming, Enterprise SaaS, Marketplace
    brand_identity: str
    allocated_budget_usd: float
    status: str = "ACTIVE"
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "company_id": self.company_id,
            "name": self.name,
            "industry_domain": self.industry_domain,
            "brand_identity": self.brand_identity,
            "allocated_budget_usd": self.allocated_budget_usd,
            "status": self.status,
            "created_at": self.created_at
        }


class MultiCompanyEngine:
    """Manages multi-tenant corporate portfolio entities across diverse software verticals."""

    def __init__(self) -> None:
        self._companies: Dict[str, CorporateEntity] = {}
        self._seed_default_companies()

    def _seed_default_companies(self) -> None:
        defaults = [
            ("Mishkat AI Corp", "EdTech Products", "AI-Powered Quranic Learning & Voice Analytics", 25000.0),
            ("Enterprise SaaS Labs", "Enterprise SaaS", "B2B Autonomous Workflow Automation Platform", 50000.0),
            ("Apex Gaming Studio", "Games Studio", "Procedural AI Game Engine & Asset Factory", 35000.0)
        ]
        for name, domain, brand, budget in defaults:
            self.register_company(name, domain, brand, budget)

    def register_company(self, name: str, industry_domain: str, brand_identity: str, budget: float = 25000.0) -> CorporateEntity:
        company_id = f"comp-{uuid.uuid4().hex[:8]}"
        company = CorporateEntity(
            company_id=company_id,
            name=name,
            industry_domain=industry_domain,
            brand_identity=brand_identity,
            allocated_budget_usd=budget
        )
        self._companies[company_id] = company
        return company

    def get_company(self, company_id: str) -> Optional[CorporateEntity]:
        return self._companies.get(company_id)

    def list_companies(self) -> List[CorporateEntity]:
        return list(self._companies.values())
