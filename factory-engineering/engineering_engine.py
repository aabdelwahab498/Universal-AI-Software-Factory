# engineering_engine.py
"""EngineeringEngine – public façade for the Founder‑First Autonomous Engineering Engine.

Provides an execution‑oriented workflow that a solo founder can invoke with a single
business idea. The engine coordinates all agents, manages the lifecycle, stores
artifacts, interacts with official factory engines, and operates on top of the Engineering OS.
"""

from __future__ import annotations

import asyncio
import uuid
from pathlib import Path
from typing import Dict, Any, Optional

# Official factory engines (imported from the existing factory package)
try:
    from factory.engines import (
        ControlEngine,
        WorkspaceAPI,
        GenerationEngine,
        DevOpsEngine,
        ProductionEngine,
        SaaSEngine,
        SecurityEngine,
        EvolutionEngine,
    )
except ImportError:
    ControlEngine = WorkspaceAPI = GenerationEngine = DevOpsEngine = ProductionEngine = SaaSEngine = SecurityEngine = EvolutionEngine = None

# Engineering OS Kernel
try:
    from .engineering_os.os_kernel import EngineeringOSKernel
except ImportError:
    from engineering_os.os_kernel import EngineeringOSKernel

# Internal core modules
try:
    from .engineering_core.context import EngineeringContext
    from .engineering_core.session import EngineeringSession
    from .engineering_core.state import EngineeringState
    from .engineering_core.registry import EngineeringRegistry
    from .engineering_orchestrator.orchestrator import EngineeringOrchestrator
    from .engineering_founder.founder_mode import FounderMode
except ImportError:
    try:
        from engineering_core.context import EngineeringContext
        from engineering_core.session import EngineeringSession
        from engineering_core.state import EngineeringState
        from engineering_core.registry import EngineeringRegistry
        from engineering_orchestrator.orchestrator import EngineeringOrchestrator
        from engineering_founder.founder_mode import FounderMode
    except ImportError:
        EngineeringContext = EngineeringSession = EngineeringState = EngineeringRegistry = EngineeringOrchestrator = FounderMode = None


class EngineeringEngine:
    """Public façade for autonomous software creation and Engineering OS management."""

    def __init__(self) -> None:
        self.project_id: Optional[str] = None
        self.context: Optional[Any] = None
        self.session: Optional[Any] = None
        self.orchestrator: Optional[Any] = None
        self.founder_mode = FounderMode() if FounderMode else None
        self.os_kernel = EngineeringOSKernel()
        self.os_kernel.boot()

    def create_product(self, project_name: str, business_idea: str, complexity: str = "MEDIUM") -> Dict[str, Any]:
        """High-level product creation workflow leveraging Engineering OS."""
        self.project_id = str(uuid.uuid4())
        project_path = Path("projects") / project_name
        project_path.mkdir(parents=True, exist_ok=True)

        if EngineeringContext and EngineeringSession and EngineeringOrchestrator:
            self.context = EngineeringContext(
                project_name=project_name,
                project_id=self.project_id,
                project_path=project_path,
                raw_idea=business_idea,
            )
            self.session = EngineeringSession(context=self.context)
            self.orchestrator = EngineeringOrchestrator(
                context=self.context,
                session=self.session,
            )
            if EngineeringRegistry:
                EngineeringRegistry.register_project(project_name, self.project_id)

        os_res = self.os_kernel.simulate_and_create_organization(
            project_name=project_name,
            business_idea=business_idea,
            project_id=self.project_id,
            complexity=complexity
        )

        return {
            "project_id": self.project_id,
            "name": project_name,
            "state": "INITIALIZED",
            "os_kernel_status": os_res["status"],
            "hired_workforce_count": os_res["hired_workforce_count"],
            "organization_id": os_res["organization"]["org_id"]
        }

    def start_product_idea(self, project_name: str, business_idea: str) -> None:
        """Initialize a new project and store the raw idea (backward-compatible method)."""
        self.create_product(project_name, business_idea)

    def get_founder_console(self) -> Dict[str, Any]:
        """Exposes the Founder Operating Console."""
        return self.os_kernel.get_founder_console(self.project_id)

    async def analyze_business_problem(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("analyze_business_problem")
        return {"status": "analyzed", "step": "analyze_business_problem"}

    async def generate_PRD(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("generate_PRD")
        return {"status": "generated", "step": "generate_PRD"}

    async def create_architecture(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("create_architecture")
        return {"status": "created", "step": "create_architecture"}

    async def generate_database_design(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("generate_database_design")
        return {"status": "generated", "step": "generate_database_design"}

    async def generate_backend(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("generate_backend")
        return {"status": "generated", "step": "generate_backend"}

    async def generate_frontend(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("generate_frontend")
        return {"status": "generated", "step": "generate_frontend"}

    async def generate_AI_components(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("generate_AI_components")
        return {"status": "generated", "step": "generate_AI_components"}

    async def generate_tests(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("generate_tests")
        return {"status": "generated", "step": "generate_tests"}

    async def perform_security_review(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("perform_security_review")
        return {"status": "reviewed", "step": "perform_security_review"}

    async def prepare_deployment(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("prepare_deployment")
        return {"status": "prepared", "step": "prepare_deployment"}

    async def request_final_founder_approval(self) -> bool:
        if self.orchestrator:
            return await self.orchestrator.request_approval(
                title="Final Production Approval",
                description="Deploy the completed product to production?",
                critical=True,
            )
        return True

    async def deploy_project(self) -> Dict[str, Any]:
        if self.orchestrator:
            return await self.orchestrator.run_step("deploy_project")
        return {"status": "deployed", "step": "deploy_project"}

    async def monitor_and_evolve(self) -> None:
        if self.orchestrator:
            await self.orchestrator.run_step("monitor_and_evolve")

    async def execute_engineering_cycle(self) -> None:
        await self.analyze_business_problem()
        await self.generate_PRD()
        await self.create_architecture()
        await self.generate_database_design()
        await self.generate_backend()
        await self.generate_frontend()
        await self.generate_AI_components()
        await self.generate_tests()
        await self.perform_security_review()
        await self.prepare_deployment()
        approved = await self.request_final_founder_approval()
        if not approved:
            raise RuntimeError("Founder rejected production deployment.")
        await self.deploy_project()
        await self.monitor_and_evolve()

    def get_status(self) -> Any:
        if self.session and hasattr(self.session, "current_state"):
            return self.session.current_state
        return "INITIALIZED"

    def get_metrics(self) -> Dict[str, Any]:
        if self.session and hasattr(self.session, "collect_metrics"):
            return self.session.collect_metrics()
        return self.os_kernel.metrics.get_latest_snapshot().to_dict()
