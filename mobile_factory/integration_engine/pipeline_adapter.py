"""
Integration Pipeline Adapter (v1.0.0)
Integrates autonomous project integration and API composition into Mobile Factory Orchestration workflows.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.integration_engine.models import IntegrationReport, ProjectIntegrationModel
from mobile_factory.integration_engine.integration_analyzer import IntegrationAnalyzer
from mobile_factory.integration_engine.api_contract import APIContractGenerator
from mobile_factory.integration_engine.service_mapper import ServiceMapper
from mobile_factory.integration_engine.frontend_connector import FrontendConnectorGenerator
from mobile_factory.integration_engine.backend_connector import BackendConnectorGenerator
from mobile_factory.integration_engine.ai_connector import AIServiceConnectorGenerator
from mobile_factory.integration_engine.environment_builder import EnvironmentBuilder
from mobile_factory.integration_engine.docker_composer import DockerComposer
from mobile_factory.integration_engine.integration_validator import IntegrationValidator
from mobile_factory.integration_engine.report_builder import IntegrationReportBuilder


class IntegrationPipelineAdapter:
    """
    Adapter component integrating project integration & API composition into factory pipeline.

    Execution Flow:
        Generated Projects
        ↓
        Integration Analyzer
        ↓
        API Contract Generator
        ↓
        Service Mapper
        ↓
        Connector Generation (Frontend, Backend, AI)
        ↓
        Environment Builder
        ↓
        Docker Composer
        ↓
        Validation Gate
        ↓
        Integration Report
    """

    def __init__(
        self,
        analyzer: Optional[IntegrationAnalyzer] = None,
        contract_generator: Optional[APIContractGenerator] = None,
        service_mapper: Optional[ServiceMapper] = None,
        frontend_gen: Optional[FrontendConnectorGenerator] = None,
        backend_gen: Optional[BackendConnectorGenerator] = None,
        ai_gen: Optional[AIServiceConnectorGenerator] = None,
        env_builder: Optional[EnvironmentBuilder] = None,
        docker_composer: Optional[DockerComposer] = None,
        validator: Optional[IntegrationValidator] = None,
        report_builder: Optional[IntegrationReportBuilder] = None
    ) -> None:
        self.analyzer = analyzer or IntegrationAnalyzer()
        self.contract_generator = contract_generator or APIContractGenerator()
        self.service_mapper = service_mapper or ServiceMapper()
        self.frontend_gen = frontend_gen or FrontendConnectorGenerator()
        self.backend_gen = backend_gen or BackendConnectorGenerator()
        self.ai_gen = ai_gen or AIServiceConnectorGenerator()
        self.env_builder = env_builder or EnvironmentBuilder()
        self.docker_composer = docker_composer or DockerComposer()
        self.validator = validator or IntegrationValidator()
        self.report_builder = report_builder or IntegrationReportBuilder()

    def integrate_projects(
        self,
        project_name: str,
        target_platforms: List[str],
        entities: List[str],
        force_missing_contracts_test: bool = False
    ) -> IntegrationReport:
        """
        Executes end-to-end project integration and API composition.

        Returns:
            IntegrationReport master report.
        """
        # 1. Integration Analysis
        model = self.analyzer.analyze_integration(project_name, target_platforms, entities)

        if force_missing_contracts_test:
            model.api_contracts = []

        # 2. API Contract Generation
        contracts = model.api_contracts

        # 3. Service Mapping Intelligence
        dep_graph = self.service_mapper.map_services(
            model.frontend_apps, model.backend_services, model.ai_services, contracts
        )

        # 4. Connector Generation (Frontend, Backend, AI)
        generated_connectors: List[str] = []
        if "FLUTTER" in target_platforms:
            flut_files = self.frontend_gen.generate_flutter_connectors(project_name, contracts)
            generated_connectors.extend(list(flut_files.keys()))

        if "REACT" in target_platforms:
            react_files = self.frontend_gen.generate_react_connectors(project_name, contracts)
            generated_connectors.extend(list(react_files.keys()))

        if "DOTNET_BACKEND" in target_platforms:
            dotnet_files = self.backend_gen.generate_dotnet_connectors(project_name, contracts)
            generated_connectors.extend(list(dotnet_files.keys()))

        if "FASTAPI_AI" in target_platforms:
            ai_files = self.ai_gen.generate_fastapi_connectors(project_name)
            generated_connectors.extend(list(ai_files.keys()))

        # 5. Environment Builder
        env_files = self.env_builder.build_environment(model)
        generated_connectors.extend(list(env_files.keys()))

        # 6. Docker Integration Composer
        docker_yml = self.docker_composer.generate_docker_compose(model)
        generated_connectors.append("docker-compose.integration.yml")

        # 7. Integration Validation Gate
        val_res = self.validator.validate_integration(model, dep_graph)

        # 8. Integration Report
        return self.report_builder.build_report(
            project_name=project_name,
            status=val_res["status"],
            dep_graph=dep_graph,
            generated_connectors=generated_connectors,
            validation_errors=val_res["errors"]
        )
