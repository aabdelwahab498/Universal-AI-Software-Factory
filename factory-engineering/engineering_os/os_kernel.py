# factory-engineering/engineering_os/os_kernel.py
"""Engineering OS Kernel - Master Operating System Kernel coordinating all engineering runtimes."""

from __future__ import annotations
from typing import Dict, Any, List, Optional

from .organization_runtime import EngineeringOrganizationRuntime, EngineeringOrganization
from .department_runtime import DepartmentRuntime
from .agent_runtime import AgentRuntime
from .resource_runtime import ResourceManager
from .workflow_runtime import WorkflowRuntime
from .engineering_economy import EngineeringEconomy
from .capability_graph import CapabilityGraph
from .dependency_graph import DependencyGraph
from .knowledge_graph import KnowledgeGraph
from .simulator import OrganizationSimulator, SimulationReport
from .sprint_engine import SprintEngine
from .communication_system import EngineeringCommunicationSystem
from .review_runtime import MultiLevelReviewRuntime
from .metrics import EngineeringMetrics
from .founder_command_center import FounderCommandCenter
from .plugin_runtime import PluginRuntime
from .marketplace import AssetMarketplace


class EngineeringOSKernel:
    """Master Operating System kernel managing the autonomous engineering company."""

    def __init__(self) -> None:
        self.agent_runtime = AgentRuntime()
        self.org_runtime = EngineeringOrganizationRuntime(agent_runtime=self.agent_runtime)
        self.department_runtime = DepartmentRuntime()
        self.resource_manager = ResourceManager()
        self.workflow_runtime = WorkflowRuntime()
        self.economy = EngineeringEconomy()
        self.capability_graph = CapabilityGraph()
        self.dependency_graph = DependencyGraph()
        self.knowledge_graph = KnowledgeGraph()
        self.simulator = OrganizationSimulator()
        self.sprint_engine = SprintEngine()
        self.communication = EngineeringCommunicationSystem()
        self.review_runtime = MultiLevelReviewRuntime()
        self.metrics = EngineeringMetrics()
        self.plugin_runtime = PluginRuntime()
        self.marketplace = AssetMarketplace()

        self.command_center = FounderCommandCenter(
            org_runtime=self.org_runtime,
            resource_manager=self.resource_manager,
            economy=self.economy,
            metrics=self.metrics,
            knowledge_graph=self.knowledge_graph,
            capability_graph=self.capability_graph,
            dependency_graph=self.dependency_graph
        )

    def boot(self) -> None:
        """Boot sequence initializing operating system runtimes and default assets."""

        # Register default marketplace assets
        self.marketplace.publish_asset("Organization", "Standard Enterprise SaaS Org", "Pre-configured 12 department engineering org", "System Kernel")
        self.marketplace.publish_asset("Workflow", "Full Stack Agile Workflow", "End-to-end spec to production workflow", "System Kernel")

    def simulate_and_create_organization(
        self,
        project_name: str,
        business_idea: str,
        project_id: str,
        complexity: str = "MEDIUM"
    ) -> Dict[str, Any]:
        """Pre-execution simulation followed by automatic organization creation and workforce hiring."""

        # 1. Run simulation
        sim_report = self.simulator.simulate(project_name, business_idea, complexity_rating=complexity)

        # 2. Create organization
        org = self.org_runtime.create_organization(f"{project_name}-Org", project_id=project_id)

        # 3. Hire virtual workforce
        hired = self.org_runtime.hire_virtual_workforce(org.org_id, sim_report.recommended_hiring)

        # 4. Register agent capabilities in graph
        for agent in hired:
            self.capability_graph.register_agent_skills(agent.agent_id, agent.skills)

        # 5. Populate initial dependency node for project
        self.dependency_graph.add_node(project_id, "Project", project_name)

        # 6. Store knowledge node
        self.knowledge_graph.add_node("Projects", project_name, {"idea": business_idea, "complexity": complexity}, tags=[project_name, complexity])

        # 7. Plan first Sprint
        sprint = self.sprint_engine.create_sprint(f"{project_name} Sprint 1")
        self.sprint_engine.start_sprint(sprint.sprint_id)

        # 8. Record metrics snapshot
        self.metrics.record_snapshot()

        return {
            "organization": org.to_dict(),
            "simulation": sim_report.to_dict(),
            "hired_workforce_count": len(hired),
            "sprint_id": sprint.sprint_id,
            "status": "ENGINEERING_OS_ACTIVE"
        }

    def get_founder_console(self, project_id: Optional[str] = None) -> Dict[str, Any]:
        return self.command_center.get_console_overview(project_id)
