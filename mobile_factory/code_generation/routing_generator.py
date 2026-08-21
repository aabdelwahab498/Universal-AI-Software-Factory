"""
Routing Code Generator (v1.0.0)
Generates routing definitions, route guards, parameters, and navigation controllers across platforms:
Flutter (GoRouter), React (React Router v6), ASP.NET Core, and FastAPI.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile


class RoutingCodeGenerator:
    """
    Generates platform routing definitions and navigation structures.
    """

    def generate_routing_module(
        self,
        entities: List[DomainEntity],
        platform: str
    ) -> List[GeneratedFile]:
        """
        Generates routing files for target platform.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []
        plat = platform.upper()

        if plat == "FLUTTER":
            files.append(self._generate_flutter_routes(entities))
        elif plat == "REACT":
            files.append(self._generate_react_routes(entities))
        elif plat == "ASPNET":
            files.append(self._generate_csharp_routes(entities))
        elif plat == "FASTAPI":
            files.append(self._generate_python_routes(entities))

        return files

    def _generate_flutter_routes(self, entities: List[DomainEntity]) -> GeneratedFile:
        route_consts = []
        for e in entities:
            name = e.entity_name
            route_consts.append(f"  static const String {name.lower()}List = '/{name.lower()}s';")
            route_consts.append(f"  static const String {name.lower()}Detail = '/{name.lower()}s/:id';")

        consts_str = "\n".join(route_consts)
        content = f"""class AppRoutes {{
  static const String home = '/';
  static const String login = '/login';
{consts_str}
}}
"""
        return GeneratedFile(
            path="lib/core/routing/app_routes.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_react_routes(self, entities: List[DomainEntity]) -> GeneratedFile:
        route_consts = []
        for e in entities:
            name = e.entity_name
            route_consts.append(f"  {name.upper()}_LIST: '/{name.lower()}s',")
            route_consts.append(f"  {name.upper()}_DETAIL: '/{name.lower()}s/:id',")

        consts_str = "\n".join(route_consts)
        content = f"""export const ROUTES = {{
  HOME: '/',
  LOGIN: '/login',
{consts_str}
}};
"""
        return GeneratedFile(
            path="src/routes/appRoutes.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )

    def _generate_csharp_routes(self, entities: List[DomainEntity]) -> GeneratedFile:
        content = """namespace WebAPI.Constants
{
    public static class ApiRoutes
    {
        public const string Base = "api/v1";
    }
}
"""
        return GeneratedFile(
            path="WebAPI/Constants/ApiRoutes.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_python_routes(self, entities: List[DomainEntity]) -> GeneratedFile:
        content = """# Router Registrations Map
API_V1_PREFIX = "/api/v1"
"""
        return GeneratedFile(
            path="app/routers/route_map.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )
