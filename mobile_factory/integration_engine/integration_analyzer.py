"""
Integration Analyzer Engine (v1.0.0)
Analyzes cross-platform projects, services, entities, and dependencies to construct ProjectIntegrationModels.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.integration_engine.models import ProjectIntegrationModel
from mobile_factory.integration_engine.api_contract import APIContractGenerator


class IntegrationAnalyzer:
    """Analyzer scanning generated projects and entities to initialize ProjectIntegrationModel."""

    def __init__(self, contract_generator: Optional[APIContractGenerator] = None) -> None:
        self.contract_generator = contract_generator or APIContractGenerator()

    def analyze_integration(
        self,
        project_name: str,
        target_platforms: List[str],
        entities: List[str]
    ) -> ProjectIntegrationModel:
        """
        Analyzes projects and entities to build a ProjectIntegrationModel.

        Returns:
            ProjectIntegrationModel containing connected apps, services, databases, and contracts.
        """
        fe_apps: List[str] = []
        be_services: List[str] = []
        ai_services: List[str] = []
        databases: List[str] = []

        if "FLUTTER" in target_platforms:
            fe_apps.append(f"{project_name}_FlutterMobile")
        if "REACT" in target_platforms:
            fe_apps.append(f"{project_name}_ReactWeb")
        if "DOTNET_BACKEND" in target_platforms:
            be_services.append(f"{project_name}_DotNetAPI")
            databases.append("PostgreSQL")
        if "FASTAPI_AI" in target_platforms:
            ai_services.append(f"{project_name}_FastAPIAgentService")

        contracts = self.contract_generator.generate_contracts(entities)

        return ProjectIntegrationModel(
            project_name=project_name,
            frontend_apps=fe_apps,
            backend_services=be_services,
            ai_services=ai_services,
            databases=databases,
            api_contracts=contracts,
            integration_status="READY"
        )
