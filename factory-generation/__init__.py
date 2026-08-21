"""
Software Generation Engine v0.19.0
Transforms Business Ideas into complete production-grade software systems autonomously.
"""

from .generation_engine import GenerationEngine
from .generation_core.generation_context import GenerationContext
from .generation_core.generation_session import GenerationSession
from .generation_core.generation_pipeline import GenerationPipeline
from .generation_core.generation_state import GenerationState, GenerationStage
from .generation_core.generation_registry import GenerationRegistry
from .generation_core.generation_metrics import GenerationMetrics

from .generation_planning import (
    SolutionPlanner, ProjectBreakdown, EpicGenerator, StoryGenerator,
    TaskGenerator, DependencyPlanner, RoadmapGenerator
)

from .generation_architect import (
    SystemArchitect, ServiceGenerator, DomainGenerator, DatabaseArchitect,
    APIArchitect, FrontendArchitect, MicroserviceGenerator, EventArchitect
)

from .generation_backend import (
    BackendCodeGenerator, ControllerGenerator, BackendServiceGenerator,
    RepositoryGenerator, EntityGenerator, DTOGenerator, MiddlewareGenerator,
    AuthenticationGenerator, AuthorizationGenerator, ConfigurationGenerator
)

from .generation_frontend import (
    FrontendCodeGenerator, PageGenerator, LayoutGenerator, ComponentGenerator,
    StateGenerator, HookGenerator, RoutingGenerator, ThemeGenerator,
    FormGenerator, DashboardGenerator
)

from .generation_ai import (
    AgentGenerator, RAGGenerator, AIWorkflowGenerator, PromptGenerator,
    ToolGenerator, MemoryGenerator, ProviderGenerator
)

from .generation_database import (
    SchemaGenerator, MigrationGenerator, SeedGenerator, IndexGenerator,
    RelationshipGenerator, QueryGenerator
)

from .generation_api import (
    RESTGenerator, GraphQLGenerator, GRPCGenerator, OpenAPIGenerator, SDKGenerator
)

from .generation_testing import (
    UnitTestGenerator, IntegrationTestGenerator, E2EGenerator,
    SecurityTestGenerator, PerformanceTestGenerator, MockGenerator
)

from .generation_infrastructure import (
    DockerGenerator, KubernetesManifestGenerator, TerraformIaCGenerator,
    GitHubActionsGenerator, AzurePipelineGenerator, CloudRunGenerator
)

from .generation_documentation import (
    ReadmeGenerator, ArchitectureDocGenerator, APIDocGenerator,
    DeveloperGuideGenerator, DeploymentGuideGenerator
)

from .generation_intelligence import (
    CodeStyleEngine, NamingEngine, TemplateEngine, ScaffoldEngine,
    CodeFormatter, QualityGenerator
)

from .generation_quality import (
    GenerationValidator, ArchitectureValidator, SecurityValidator,
    DependencyValidator, QualityPipelineValidator
)

from .generation_incremental import (
    ChangeDetector, ImpactGenerator, PartialRegenerator,
    MergeGenerator, ConflictGenerator
)

from .generation_memory import (
    GenerationMemoryEngine, TemplateRegistry, PatternRegistry, BestPracticeRegistry
)

__version__ = "0.19.0"
