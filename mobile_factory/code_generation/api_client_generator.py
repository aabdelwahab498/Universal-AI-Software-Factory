"""
API Client Generator (v1.0.0)
Generates strongly-typed HTTP API client services with authentication header interceptors,
error handling, and endpoint methods for Flutter (Dio/http) and React (Axios/Fetch).
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.code_generation.models import DomainEntity, GeneratedFile


class APIClientGenerator:
    """
    Generates typed frontend/mobile API Client connectors.
    """

    def generate_api_clients(
        self,
        project_name: str,
        entities: List[DomainEntity],
        platform: str
    ) -> List[GeneratedFile]:
        """
        Generates API client code for target platform.

        Returns:
            List of GeneratedFile objects.
        """
        files: List[GeneratedFile] = []
        plat = platform.upper()

        if plat == "FLUTTER":
            files.append(self._generate_flutter_api_client(project_name))
        elif plat == "REACT":
            files.append(self._generate_react_api_client(project_name))

        return files

    def _generate_flutter_api_client(self, project_name: str) -> GeneratedFile:
        content = f"""import 'package:dio/dio.dart';

class FactoryApiClient {{
  final Dio _dio;

  FactoryApiClient({{required String baseUrl}})
      : _dio = Dio(BaseOptions(
          baseUrl: baseUrl,
          connectTimeout: const Duration(seconds: 15),
          receiveTimeout: const Duration(seconds: 15),
          headers: {{'Content-Type': 'application/json'}},
        )) {{
    _dio.interceptors.add(InterceptorsWrapper(
      onRequest: (options, handler) {{
        // Auth interceptor logic
        return handler.next(options);
      }},
      onError: (error, handler) {{
        return handler.next(error);
      }},
    ));
  }}

  Future<Response> get(String endpoint, {{Map<String, dynamic>? queryParameters}}) async {{
    return await _dio.get(endpoint, queryParameters: queryParameters);
  }}

  Future<Response> post(String endpoint, {{dynamic data}}) async {{
    return await _dio.post(endpoint, data: data);
  }}
}}
"""
        return GeneratedFile(
            path="lib/core/api/factory_api_client.dart",
            content=content.strip(),
            file_type="DART",
            platform="FLUTTER"
        )

    def _generate_react_api_client(self, project_name: str) -> GeneratedFile:
        content = f"""import axios from 'axios';

export const factoryApiClient = axios.create({{
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:5000/api/v1',
  timeout: 15000,
  headers: {{
    'Content-Type': 'application/json',
  }},
}});

factoryApiClient.interceptors.request.use((config) => {{
  const token = localStorage.getItem('token');
  if (token && config.headers) {{
    config.headers.Authorization = `Bearer ${{token}}`;
  }}
  return config;
}});
"""
        return GeneratedFile(
            path="src/api/factoryApiClient.ts",
            content=content.strip(),
            file_type="TS",
            platform="REACT"
        )
