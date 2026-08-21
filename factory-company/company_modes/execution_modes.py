# factory-company/company_modes/execution_modes.py
"""Company Execution Modes - Strategic profile configurations adjusting budget, risk, and approvals."""

from __future__ import annotations
from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass


class CompanyModeType(Enum):
    FOUNDER = "FOUNDER"
    STARTUP = "STARTUP"
    AGENCY = "AGENCY"
    ENTERPRISE = "ENTERPRISE"
    SAAS = "SAAS"
    CONSULTING = "CONSULTING"
    MARKETPLACE = "MARKETPLACE"


@dataclass
class ModeProfile:
    mode: CompanyModeType
    name: str
    description: str
    budget_multiplier: float
    speed_factor: float
    risk_tolerance: float  # 0.0 (strict) to 1.0 (permissive)
    quality_threshold: float
    parallelism_limit: int
    strict_approvals: bool


class ExecutionModesManager:
    """Manages execution modes for company operations."""

    def __init__(self) -> None:
        self.profiles: Dict[CompanyModeType, ModeProfile] = {
            CompanyModeType.FOUNDER: ModeProfile(
                mode=CompanyModeType.FOUNDER,
                name="Founder Mode",
                description="Maximum speed, lean AI costs, high autonomy, 1-click founder approvals",
                budget_multiplier=0.8,
                speed_factor=2.0,
                risk_tolerance=0.4,
                quality_threshold=90.0,
                parallelism_limit=8,
                strict_approvals=False
            ),
            CompanyModeType.STARTUP: ModeProfile(
                mode=CompanyModeType.STARTUP,
                name="Startup Mode",
                description="Fast MVP velocity, rapid iteration, balanced cost and growth focus",
                budget_multiplier=1.0,
                speed_factor=1.5,
                risk_tolerance=0.5,
                quality_threshold=92.0,
                parallelism_limit=10,
                strict_approvals=False
            ),
            CompanyModeType.AGENCY: ModeProfile(
                mode=CompanyModeType.AGENCY,
                name="Agency Mode",
                description="Client deliverable focus, strict milestone deadlines, artifact showcase",
                budget_multiplier=1.2,
                speed_factor=1.2,
                risk_tolerance=0.3,
                quality_threshold=95.0,
                parallelism_limit=12,
                strict_approvals=True
            ),
            CompanyModeType.ENTERPRISE: ModeProfile(
                mode=CompanyModeType.ENTERPRISE,
                name="Enterprise Mode",
                description="Zero-trust security, strict governance boards, 99.99% reliability SLAs",
                budget_multiplier=2.5,
                speed_factor=1.0,
                risk_tolerance=0.1,
                quality_threshold=98.5,
                parallelism_limit=16,
                strict_approvals=True
            ),
            CompanyModeType.SAAS: ModeProfile(
                mode=CompanyModeType.SAAS,
                name="SaaS Mode",
                description="Multi-tenant scaling, subscription billing integration, MRR/ARR focus",
                budget_multiplier=1.5,
                speed_factor=1.3,
                risk_tolerance=0.2,
                quality_threshold=95.0,
                parallelism_limit=12,
                strict_approvals=True
            ),
            CompanyModeType.CONSULTING: ModeProfile(
                mode=CompanyModeType.CONSULTING,
                name="Consulting Mode",
                description="High architectural documentation, ADR reviews, white-glove delivery",
                budget_multiplier=1.3,
                speed_factor=1.1,
                risk_tolerance=0.2,
                quality_threshold=96.0,
                parallelism_limit=8,
                strict_approvals=True
            ),
            CompanyModeType.MARKETPLACE: ModeProfile(
                mode=CompanyModeType.MARKETPLACE,
                name="Marketplace Mode",
                description="Publishable template assets, reusable packager, community distribution",
                budget_multiplier=1.1,
                speed_factor=1.4,
                risk_tolerance=0.3,
                quality_threshold=94.0,
                parallelism_limit=10,
                strict_approvals=False
            )
        }
        self.current_mode: CompanyModeType = CompanyModeType.FOUNDER

    def set_mode(self, mode: CompanyModeType) -> ModeProfile:
        self.current_mode = mode
        return self.profiles[mode]

    def get_current_profile(self) -> ModeProfile:
        return self.profiles[self.current_mode]
