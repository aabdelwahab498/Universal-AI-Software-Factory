"""
Dependency Injection Generator (v1.0.0)
Generates platform-specific Dependency Injection configurations: C# IServiceCollection extensions,
Python Depends providers, Dart GetIt service locator setup, and TypeScript React context DI.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile


class DependencyInjectionGenerator:
    """
    Generates platform-specific Dependency Injection code.
    Supports ASP.NET Core, FastAPI, Flutter, and React.
    """

    def generate_di_configurations(
        self,
        project_name: str,
        entities: List[DomainEntity],
        platform: str
    ) -> List[GeneratedFile]:
        """
        Generates DI files for the specified platform.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []
        plat = platform.upper()

        if plat == "ASPNET":
            files.append(self._generate_csharp_di(entities))
        elif plat == "FASTAPI":
            files.append(self._generate_python_di(entities))
        elif plat == "FLUTTER":
            files.append(self._generate_dart_di(entities))
        elif plat == "REACT":
            files.append(self._generate_ts_di(entities))

        return files

    def _generate_csharp_di(self, entities: List[DomainEntity]) -> GeneratedFile:
        registrations = []
        for e in entities:
            name = e.entity_name
            registrations.append(f"            services.AddScoped<I{name}Repository, {name}Repository>();")
            registrations.append(f"            services.AddScoped<{name}ApplicationService>();")

        regs_str = "\n".join(registrations)
        content = f"""namespace Infrastructure.DependencyInjection
{{
    using Microsoft.Extensions.DependencyInjection;
    using Domain.Repositories;
    using Infrastructure.Repositories;
    using Application.Services;

    public static class DependencyInjectionExtensions
    {{
        public static IServiceCollection AddApplicationServices(this IServiceCollection services)
        {{
{regs_str}
            return services;
        }}
    }}
}}
"""
        return GeneratedFile(
            path="Infrastructure/DependencyInjection/DependencyInjectionExtensions.cs",
            content=content.strip(),
            file_type="CSHARP",
            platform="ASPNET"
        )

    def _generate_python_di(self, entities: List[DomainEntity]) -> GeneratedFile:
        providers = []
        for e in entities:
            name = e.entity_name
            name_lower = name.lower()
            providers.append(f"""def get_{name_lower}_service() -> {name}Service:
    return {name}Service()""")

        provs_str = "\n\n".join(providers)
        content = f"""from app.services import *

{provs_str}
"""
        return GeneratedFile(
            path="app/core/service_container.py",
            content=content.strip(),
            file_type="PYTHON",
            platform="FASTAPI"
        )

    def _generate_dart_di(self, entities: List[DomainEntity]) -> GeneratedFile:
        registrations = []
        for e in entities:
            name = e.entity_name
            name_lower = name.lower()
            registrations.append(f"""  // {name} Layer Registrations
  sl.registerLazySingleton<{name}RemoteDatasource>(() => {name}RemoteDatasourceImpl(sl()));
  sl.registerLazySingleton<{name}Repository>(() => {name}RepositoryImpl(sl()));
  sl.registerLazySingleton(() => Get{name}sUseCase(sl()));
  sl.registerFactory(() => {name}Cubit(sl()));""")

        regs_str = "\n\n".join(registrations)
        content = f"""import 'package:get_it/get_it.dart';
import '../../core/network/api_client.dart';

final sl = GetIt.instance;

Future<void> initDependencies() async {{
  sl.registerLazySingleton<ApiClient>(() => ApiClient(baseUrl: 'http://localhost:5000/api/v1'));

{regs_str}
}}
"""
        return GeneratedFile(
            path="lib/core/di/service_locator.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_ts_di(self, entities: List[DomainEntity]) -> GeneratedFile:
        registrations = []
        for e in entities:
            name = e.entity_name
            registrations.append(f"  {name.lower()}Service: {name.lower()}ApiService,")

        regs_str = "\n".join(registrations)
        content = f"""import React, {{ createContext, useContext }} from 'react';
import {{ apiClient }} from '../api/client';

export const ServiceContext = createContext({{
{regs_str}
  apiClient,
}});

export const useServices = () => useContext(ServiceContext);
"""
        return GeneratedFile(
            path="src/context/ServiceContext.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )
