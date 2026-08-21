"""
Frontend Connector Generator (v1.0.0)
Generates typed network API clients, environment configs, and auth interceptors for Flutter and React applications.
"""

from __future__ import annotations
from typing import Dict, Any, List
from mobile_factory.integration_engine.models import APIContract


class FrontendConnectorGenerator:
    """Generator component creating frontend API connectors and network clients."""

    def generate_flutter_connectors(self, project_name: str, contracts: List[APIContract]) -> Dict[str, str]:
        """
        Generates Flutter network client and environment configuration files.

        Returns:
            Dict mapping relative file paths to generated source code strings.
        """
        files: Dict[str, str] = {}

        # 1. lib/core/config/environment.dart
        files["lib/core/config/environment.dart"] = f"""class Environment {{
  static const String baseUrl = String.fromEnvironment('API_BASE_URL', defaultValue: 'http://localhost:5000');
  static const String aiServiceUrl = String.fromEnvironment('AI_SERVICE_URL', defaultValue: 'http://localhost:8000');
}}
"""

        # 2. lib/core/network/api_client.dart
        files["lib/core/network/api_client.dart"] = """import 'package:http/http.dart' as http;
import '../config/environment.dart';

class ApiClient {
  final http.Client client;
  ApiClient({http.Client? client}) : client = client ?? http.Client();

  Future<http.Response> get(String path, {String? token}) async {
    final uri = Uri.parse('${Environment.baseUrl}$path');
    final headers = {'Content-Type': 'application/json'};
    if (token != null) headers['Authorization'] = 'Bearer $token';
    return await client.get(uri, headers: headers);
  }

  Future<http.Response> post(String path, {required String body, String? token}) async {
    final uri = Uri.parse('${Environment.baseUrl}$path');
    final headers = {'Content-Type': 'application/json'};
    if (token != null) headers['Authorization'] = 'Bearer $token';
    return await client.post(uri, headers: headers, body: body);
  }
}
"""

        # 3. lib/data/remote/api_service.dart
        methods: List[str] = []
        for contract in contracts:
            for ep in contract.endpoints:
                fn_name = ep.path.strip("/").replace("/", "_").replace("{", "").replace("}", "")
                methods.append(f"  Future<dynamic> {fn_name}() async => await client.get('{ep.path}');")

        files["lib/data/remote/api_service.dart"] = f"""import '../../core/network/api_client.dart';

class ApiService {{
  final ApiClient client;
  ApiService(this.client);

{chr(10).join(methods)}
}}
"""
        return files

    def generate_react_connectors(self, project_name: str, contracts: List[APIContract]) -> Dict[str, str]:
        """
        Generates React network client and environment configuration files.

        Returns:
            Dict mapping relative file paths to generated source code strings.
        """
        files: Dict[str, str] = {}

        # 1. src/config/environment.ts
        files["src/config/environment.ts"] = """export const environment = {
  baseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000',
  aiServiceUrl: import.meta.env.VITE_AI_SERVICE_URL || 'http://localhost:8000',
};
"""

        # 2. src/api/client.ts
        files["src/api/client.ts"] = """import axios from 'axios';
import { environment } from '../config/environment';

export const apiClient = axios.create({
  baseURL: environment.baseUrl,
  headers: { 'Content-Type': 'application/json' },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('jwt_token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
"""

        # 3. src/services/apiService.ts
        funcs: List[str] = []
        for contract in contracts:
            for ep in contract.endpoints:
                fn_name = ep.path.strip("/").replace("/", "_").replace("{", "").replace("}", "")
                funcs.append(f"export const {fn_name} = async () => (await apiClient.{ep.http_method.lower()}('{ep.path}')).data;")

        files["src/services/apiService.ts"] = f"""import {{ apiClient }} from '../api/client';

{chr(10).join(funcs)}
"""
        return files
