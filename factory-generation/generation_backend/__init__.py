"""
Backend Generator (v0.19.0)
Core backend code generator for ASP.NET Core, NestJS, FastAPI, Express, Spring Boot.
Includes controllers, services, repositories, entities, DTOs, middleware, authentication, authorization, configuration.
"""

from .backend_generator import BackendCodeGenerator
from .controller_generator import ControllerGenerator
from .service_generator import BackendServiceGenerator
from .repository_generator import RepositoryGenerator
from .entity_generator import EntityGenerator
from .dto_generator import DTOGenerator
from .middleware_generator import MiddlewareGenerator
from .authentication_generator import AuthenticationGenerator
from .authorization_generator import AuthorizationGenerator
from .configuration_generator import ConfigurationGenerator
