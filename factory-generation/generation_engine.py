"""
Generation Engine (v0.19.0)
Master Coordinator Facade for Software Generation Engine v0.19.0.
Unifies Planning, Architecture, Backend, Frontend, AI Services, Database, API, Testing, Infrastructure,
Documentation, Code Intelligence, Quality Pipeline, Incremental Regeneration, and Generation Memory.
Communicates through ControlEngine v0.13.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

gen_dir = Path(__file__).resolve().parent
workspace_dir = gen_dir.parent

for p in [str(gen_dir), str(workspace_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

try:
    from .generation_core.generation_context import GenerationContext
    from .generation_core.generation_session import GenerationSession
    from .generation_core.generation_pipeline import GenerationPipeline
    from .generation_core.generation_state import GenerationState, GenerationStage
    from .generation_core.generation_registry import GenerationRegistry
    from .generation_core.generation_metrics import GenerationMetrics

    from .generation_planning.solution_planner import SolutionPlanner
    from .generation_planning.project_breakdown import ProjectBreakdown
    from .generation_planning.epic_generator import EpicGenerator
    from .generation_planning.story_generator import StoryGenerator
    from .generation_planning.task_generator import TaskGenerator
    from .generation_planning.dependency_planner import DependencyPlanner
    from .generation_planning.roadmap_generator import RoadmapGenerator

    from .generation_architect.system_architect import SystemArchitect
    from .generation_architect.service_generator import ServiceGenerator
    from .generation_architect.domain_generator import DomainGenerator
    from .generation_architect.database_generator import DatabaseArchitect
    from .generation_architect.api_generator import APIArchitect
    from .generation_architect.frontend_architect import FrontendArchitect
    from .generation_architect.microservice_generator import MicroserviceGenerator
    from .generation_architect.event_architect import EventArchitect

    from .generation_backend.backend_generator import BackendCodeGenerator
    from .generation_backend.controller_generator import ControllerGenerator
    from .generation_backend.service_generator import BackendServiceGenerator
    from .generation_backend.repository_generator import RepositoryGenerator
    from .generation_backend.entity_generator import EntityGenerator
    from .generation_backend.dto_generator import DTOGenerator
    from .generation_backend.middleware_generator import MiddlewareGenerator
    from .generation_backend.authentication_generator import AuthenticationGenerator
    from .generation_backend.authorization_generator import AuthorizationGenerator
    from .generation_backend.configuration_generator import ConfigurationGenerator

    from .generation_frontend.frontend_generator import FrontendCodeGenerator
    from .generation_frontend.page_generator import PageGenerator
    from .generation_frontend.layout_generator import LayoutGenerator
    from .generation_frontend.component_generator import ComponentGenerator
    from .generation_frontend.state_generator import StateGenerator
    from .generation_frontend.hook_generator import HookGenerator
    from .generation_frontend.routing_generator import RoutingGenerator
    from .generation_frontend.theme_generator import ThemeGenerator
    from .generation_frontend.form_generator import FormGenerator
    from .generation_frontend.dashboard_generator import DashboardGenerator

    from .generation_ai.agent_generator import AgentGenerator
    from .generation_ai.rag_generator import RAGGenerator
    from .generation_ai.workflow_generator import AIWorkflowGenerator
    from .generation_ai.prompt_generator import PromptGenerator
    from .generation_ai.tool_generator import ToolGenerator
    from .generation_ai.memory_generator import MemoryGenerator
    from .generation_ai.provider_generator import ProviderGenerator

    from .generation_database.schema_generator import SchemaGenerator
    from .generation_database.migration_generator import MigrationGenerator
    from .generation_database.seed_generator import SeedGenerator
    from .generation_database.index_generator import IndexGenerator
    from .generation_database.relationship_generator import RelationshipGenerator
    from .generation_database.query_generator import QueryGenerator

    from .generation_api.rest_generator import RESTGenerator
    from .generation_api.graphql_generator import GraphQLGenerator
    from .generation_api.grpc_generator import GRPCGenerator
    from .generation_api.openapi_generator import OpenAPIGenerator
    from .generation_api.sdk_generator import SDKGenerator

    from .generation_testing.unit_test_generator import UnitTestGenerator
    from .generation_testing.integration_test_generator import IntegrationTestGenerator
    from .generation_testing.e2e_generator import E2EGenerator
    from .generation_testing.security_test_generator import SecurityTestGenerator
    from .generation_testing.performance_test_generator import PerformanceTestGenerator
    from .generation_testing.mock_generator import MockGenerator

    from .generation_infrastructure.docker_generator import DockerGenerator
    from .generation_infrastructure.kubernetes_generator import KubernetesManifestGenerator
    from .generation_infrastructure.terraform_generator import TerraformIaCGenerator
    from .generation_infrastructure.github_actions_generator import GitHubActionsGenerator
    from .generation_infrastructure.azure_pipeline_generator import AzurePipelineGenerator
    from .generation_infrastructure.cloud_run_generator import CloudRunGenerator

    from .generation_documentation.readme_generator import ReadmeGenerator
    from .generation_documentation.architecture_doc_generator import ArchitectureDocGenerator
    from .generation_documentation.api_doc_generator import APIDocGenerator
    from .generation_documentation.developer_guide_generator import DeveloperGuideGenerator
    from .generation_documentation.deployment_guide_generator import DeploymentGuideGenerator

    from .generation_intelligence.code_style_engine import CodeStyleEngine
    from .generation_intelligence.naming_engine import NamingEngine
    from .generation_intelligence.template_engine import TemplateEngine
    from .generation_intelligence.scaffold_engine import ScaffoldEngine
    from .generation_intelligence.code_formatter import CodeFormatter
    from .generation_intelligence.quality_generator import QualityGenerator

    from .generation_quality.generation_validator import GenerationValidator
    from .generation_quality.architecture_validator import ArchitectureValidator
    from .generation_quality.security_validator import SecurityValidator
    from .generation_quality.dependency_validator import DependencyValidator
    from .generation_quality.quality_validator import QualityPipelineValidator

    from .generation_incremental.change_detector import ChangeDetector
    from .generation_incremental.impact_generator import ImpactGenerator
    from .generation_incremental.partial_regenerator import PartialRegenerator
    from .generation_incremental.merge_generator import MergeGenerator
    from .generation_incremental.conflict_generator import ConflictGenerator

    from .generation_memory.generation_memory import GenerationMemoryEngine
    from .generation_memory.template_registry import TemplateRegistry
    from .generation_memory.pattern_registry import PatternRegistry
    from .generation_memory.best_practice_registry import BestPracticeRegistry
except ImportError:
    from generation_core.generation_context import GenerationContext
    from generation_core.generation_session import GenerationSession
    from generation_core.generation_pipeline import GenerationPipeline
    from generation_core.generation_state import GenerationState, GenerationStage
    from generation_core.generation_registry import GenerationRegistry
    from generation_core.generation_metrics import GenerationMetrics

    from generation_planning.solution_planner import SolutionPlanner
    from generation_planning.project_breakdown import ProjectBreakdown
    from generation_planning.epic_generator import EpicGenerator
    from generation_planning.story_generator import StoryGenerator
    from generation_planning.task_generator import TaskGenerator
    from generation_planning.dependency_planner import DependencyPlanner
    from generation_planning.roadmap_generator import RoadmapGenerator

    from generation_architect.system_architect import SystemArchitect
    from generation_architect.service_generator import ServiceGenerator
    from generation_architect.domain_generator import DomainGenerator
    from generation_architect.database_generator import DatabaseArchitect
    from generation_architect.api_generator import APIArchitect
    from generation_architect.frontend_architect import FrontendArchitect
    from generation_architect.microservice_generator import MicroserviceGenerator
    from generation_architect.event_architect import EventArchitect

    from generation_backend.backend_generator import BackendCodeGenerator
    from generation_backend.controller_generator import ControllerGenerator
    from generation_backend.service_generator import BackendServiceGenerator
    from generation_backend.repository_generator import RepositoryGenerator
    from generation_backend.entity_generator import EntityGenerator
    from generation_backend.dto_generator import DTOGenerator
    from generation_backend.middleware_generator import MiddlewareGenerator
    from generation_backend.authentication_generator import AuthenticationGenerator
    from generation_backend.authorization_generator import AuthorizationGenerator
    from generation_backend.configuration_generator import ConfigurationGenerator

    from generation_frontend.frontend_generator import FrontendCodeGenerator
    from generation_frontend.page_generator import PageGenerator
    from generation_frontend.layout_generator import LayoutGenerator
    from generation_frontend.component_generator import ComponentGenerator
    from generation_frontend.state_generator import StateGenerator
    from generation_frontend.hook_generator import HookGenerator
    from generation_frontend.routing_generator import RoutingGenerator
    from generation_frontend.theme_generator import ThemeGenerator
    from generation_frontend.form_generator import FormGenerator
    from generation_frontend.dashboard_generator import DashboardGenerator

    from generation_ai.agent_generator import AgentGenerator
    from generation_ai.rag_generator import RAGGenerator
    from generation_ai.workflow_generator import AIWorkflowGenerator
    from generation_ai.prompt_generator import PromptGenerator
    from generation_ai.tool_generator import ToolGenerator
    from generation_ai.memory_generator import MemoryGenerator
    from generation_ai.provider_generator import ProviderGenerator

    from generation_database.schema_generator import SchemaGenerator
    from generation_database.migration_generator import MigrationGenerator
    from generation_database.seed_generator import SeedGenerator
    from generation_database.index_generator import IndexGenerator
    from generation_database.relationship_generator import RelationshipGenerator
    from generation_database.query_generator import QueryGenerator

    from generation_api.rest_generator import RESTGenerator
    from generation_api.graphql_generator import GraphQLGenerator
    from generation_api.grpc_generator import GRPCGenerator
    from generation_api.openapi_generator import OpenAPIGenerator
    from generation_api.sdk_generator import SDKGenerator

    from generation_testing.unit_test_generator import UnitTestGenerator
    from generation_testing.integration_test_generator import IntegrationTestGenerator
    from generation_testing.e2e_generator import E2EGenerator
    from generation_testing.security_test_generator import SecurityTestGenerator
    from generation_testing.performance_test_generator import PerformanceTestGenerator
    from generation_testing.mock_generator import MockGenerator

    from generation_infrastructure.docker_generator import DockerGenerator
    from generation_infrastructure.kubernetes_generator import KubernetesManifestGenerator
    from generation_infrastructure.terraform_generator import TerraformIaCGenerator
    from generation_infrastructure.github_actions_generator import GitHubActionsGenerator
    from generation_infrastructure.azure_pipeline_generator import AzurePipelineGenerator
    from generation_infrastructure.cloud_run_generator import CloudRunGenerator

    from generation_documentation.readme_generator import ReadmeGenerator
    from generation_documentation.architecture_doc_generator import ArchitectureDocGenerator
    from generation_documentation.api_doc_generator import APIDocGenerator
    from generation_documentation.developer_guide_generator import DeveloperGuideGenerator
    from generation_documentation.deployment_guide_generator import DeploymentGuideGenerator

    from generation_intelligence.code_style_engine import CodeStyleEngine
    from generation_intelligence.naming_engine import NamingEngine
    from generation_intelligence.template_engine import TemplateEngine
    from generation_intelligence.scaffold_engine import ScaffoldEngine
    from generation_intelligence.code_formatter import CodeFormatter
    from generation_intelligence.quality_generator import QualityGenerator

    from generation_quality.generation_validator import GenerationValidator
    from generation_quality.architecture_validator import ArchitectureValidator
    from generation_quality.security_validator import SecurityValidator
    from generation_quality.dependency_validator import DependencyValidator
    from generation_quality.quality_validator import QualityPipelineValidator

    from generation_incremental.change_detector import ChangeDetector
    from generation_incremental.impact_generator import ImpactGenerator
    from generation_incremental.partial_regenerator import PartialRegenerator
    from generation_incremental.merge_generator import MergeGenerator
    from generation_incremental.conflict_generator import ConflictGenerator

    from generation_memory.generation_memory import GenerationMemoryEngine
    from generation_memory.template_registry import TemplateRegistry
    from generation_memory.pattern_registry import PatternRegistry
    from generation_memory.best_practice_registry import BestPracticeRegistry


class GenerationEngine:
    """
    Master Facade for Software Generation Engine (v0.19.0).
    Transforms Business Ideas into complete production-grade software repositories autonomously.
    """

    def __init__(self):
        # 1. Core
        self.registry = GenerationRegistry()
        self.metrics = GenerationMetrics()

        # 2. Planning
        self.solution_planner = SolutionPlanner()
        self.project_breakdown = ProjectBreakdown()
        self.epic_generator = EpicGenerator()
        self.story_generator = StoryGenerator()
        self.task_generator = TaskGenerator()
        self.dependency_planner = DependencyPlanner()
        self.roadmap_generator = RoadmapGenerator()

        # 3. Architecture
        self.system_architect = SystemArchitect()
        self.service_generator = ServiceGenerator()
        self.domain_generator = DomainGenerator()
        self.database_architect = DatabaseArchitect()
        self.api_architect = APIArchitect()
        self.frontend_architect = FrontendArchitect()
        self.microservice_generator = MicroserviceGenerator()
        self.event_architect = EventArchitect()

        # 4. Backend
        self.backend_generator = BackendCodeGenerator()
        self.controller_generator = ControllerGenerator()
        self.backend_service_generator = BackendServiceGenerator()
        self.repository_generator = RepositoryGenerator()
        self.entity_generator = EntityGenerator()
        self.dto_generator = DTOGenerator()
        self.middleware_generator = MiddlewareGenerator()
        self.authentication_generator = AuthenticationGenerator()
        self.authorization_generator = AuthorizationGenerator()
        self.configuration_generator = ConfigurationGenerator()

        # 5. Frontend
        self.frontend_generator = FrontendCodeGenerator()
        self.page_generator = PageGenerator()
        self.layout_generator = LayoutGenerator()
        self.component_generator = ComponentGenerator()
        self.state_generator = StateGenerator()
        self.hook_generator = HookGenerator()
        self.routing_generator = RoutingGenerator()
        self.theme_generator = ThemeGenerator()
        self.form_generator = FormGenerator()
        self.dashboard_generator = DashboardGenerator()

        # 6. AI Generator
        self.agent_generator = AgentGenerator()
        self.rag_generator = RAGGenerator()
        self.workflow_generator = AIWorkflowGenerator()
        self.prompt_generator = PromptGenerator()
        self.tool_generator = ToolGenerator()
        self.memory_generator = MemoryGenerator()
        self.provider_generator = ProviderGenerator()

        # 7. Database
        self.schema_generator = SchemaGenerator()
        self.migration_generator = MigrationGenerator()
        self.seed_generator = SeedGenerator()
        self.index_generator = IndexGenerator()
        self.relationship_generator = RelationshipGenerator()
        self.query_generator = QueryGenerator()

        # 8. API
        self.rest_generator = RESTGenerator()
        self.graphql_generator = GraphQLGenerator()
        self.grpc_generator = GRPCGenerator()
        self.openapi_generator = OpenAPIGenerator()
        self.sdk_generator = SDKGenerator()

        # 9. Testing
        self.unit_test_generator = UnitTestGenerator()
        self.integration_test_generator = IntegrationTestGenerator()
        self.e2e_generator = E2EGenerator()
        self.security_test_generator = SecurityTestGenerator()
        self.performance_test_generator = PerformanceTestGenerator()
        self.mock_generator = MockGenerator()

        # 10. Infrastructure
        self.docker_generator = DockerGenerator()
        self.kubernetes_generator = KubernetesManifestGenerator()
        self.terraform_generator = TerraformIaCGenerator()
        self.github_actions_generator = GitHubActionsGenerator()
        self.azure_pipeline_generator = AzurePipelineGenerator()
        self.cloud_run_generator = CloudRunGenerator()

        # 11. Documentation
        self.readme_generator = ReadmeGenerator()
        self.architecture_doc_generator = ArchitectureDocGenerator()
        self.api_doc_generator = APIDocGenerator()
        self.developer_guide_generator = DeveloperGuideGenerator()
        self.deployment_guide_generator = DeploymentGuideGenerator()

        # 12. Intelligence
        self.code_style_engine = CodeStyleEngine()
        self.naming_engine = NamingEngine()
        self.template_engine = TemplateEngine()
        self.scaffold_engine = ScaffoldEngine()
        self.code_formatter = CodeFormatter()
        self.quality_generator = QualityGenerator()

        # 13. Quality Pipeline
        self.generation_validator = GenerationValidator()
        self.architecture_validator = ArchitectureValidator()
        self.security_validator = SecurityValidator()
        self.dependency_validator = DependencyValidator()
        self.quality_pipeline_validator = QualityPipelineValidator(
            generation_validator=self.generation_validator,
            architecture_validator=self.architecture_validator,
            security_validator=self.security_validator,
            dependency_validator=self.dependency_validator
        )

        # 14. Incremental
        self.change_detector = ChangeDetector()
        self.impact_generator = ImpactGenerator()
        self.partial_regenerator = PartialRegenerator()
        self.merge_generator = MergeGenerator()
        self.conflict_generator = ConflictGenerator()

        # 15. Memory
        self.generation_memory = GenerationMemoryEngine()
        self.template_registry = TemplateRegistry()
        self.pattern_registry = PatternRegistry()
        self.best_practice_registry = BestPracticeRegistry()

    def generate_full_software_system(self, context: Optional[GenerationContext] = None) -> Dict[str, Any]:
        """
        End-to-End Autonomous Software Generation Pipeline.
        Transforms Business Idea -> Requirements -> Architecture -> Database -> Backend -> Frontend -> AI Services -> Infrastructure -> Tests -> Documentation.
        """
        ctx = context or GenerationContext()
        session = GenerationSession()
        pipeline = GenerationPipeline(ctx, session)

        manifest: Dict[str, str] = {}

        # 1. Backend Code
        be_files = self.backend_generator.generate_backend(ctx.backend_framework, ctx.language)
        manifest.update(be_files)

        # 2. Frontend Code
        fe_files = self.frontend_generator.generate_frontend(ctx.frontend_framework)
        manifest.update(fe_files)

        # 3. Database Schema
        schema_sql = self.schema_generator.generate_schema(ctx.database_type)
        manifest["db/schema.sql"] = schema_sql

        # 4. Infrastructure (Docker & K8s & CI)
        manifest["Dockerfile"] = self.docker_generator.generate_dockerfile(ctx.language)
        manifest["docker-compose.yml"] = self.docker_generator.generate_docker_compose()
        manifest["k8s/deployment.yaml"] = self.kubernetes_generator.generate_k8s_deployment(ctx.project_name)
        manifest[".github/workflows/ci.yml"] = self.github_actions_generator.generate_ci_workflow()

        # 5. Tests
        manifest["tests/test_unit.py"] = self.unit_test_generator.generate_unit_tests("core_service")
        manifest["tests/test_api_integration.py"] = self.integration_test_generator.generate_api_integration_tests()

        # 6. Documentation
        manifest["README.md"] = self.readme_generator.generate_readme(ctx.project_name)
        manifest["ARCHITECTURE.md"] = self.architecture_doc_generator.generate_architecture_doc(ctx.project_name)
        manifest["API_GUIDE.md"] = self.api_doc_generator.generate_api_doc()

        # Record metrics & session
        for path, code in manifest.items():
            session.add_generated_file(path, code)
            self.metrics.record_file_generation(path, code)

        # Audit against Quality Pipeline (SecurityEngine, KnowledgeEngine, ReviewEngine, EvolutionEngine, Stack Adapters)
        audit_result = self.quality_pipeline_validator.audit_and_accept_generated_artifacts(manifest, ctx)

        return {
            "session_id": session.session_id,
            "project_name": ctx.project_name,
            "manifest": session.get_manifest(),
            "metrics": self.metrics.get_metrics_summary(),
            "quality_audit": audit_result,
            "status": "ACCEPTED" if audit_result["accepted"] else "REJECTED"
        }
