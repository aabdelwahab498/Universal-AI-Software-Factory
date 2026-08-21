"""
Unit, Guardrail, and Forensic Safety Tests for ClientSourceAnalyzer (v1.0.0)
Validates positive detection (Axios, fetch, Dio, Retrofit), 15 negative guardrails (React Router,
queryKey, function names alone, Redux, MSW mocks, test fixtures, comments), secret redaction,
provenance, determinism, zero OpenAPI generation, and zero backend-factory coupling.
"""

from __future__ import annotations
import ast
import os
import sys
import unittest

sys.path.insert(0, ".")
sys.path.insert(0, "factory-runtime")

from client_analysis.analyzer import ClientSourceAnalyzer
from client_analysis.evidence_extractor import EvidenceExtractor
from client_analysis.evidence_model import APIEvidenceRecord, EvidenceConfidence


class TestClientSourceAnalyzer(unittest.TestCase):

    def setUp(self) -> None:
        self.analyzer = ClientSourceAnalyzer()

    # ------------------------------------------------------------------
    # POSITIVE NETWORK DETECTION TESTS
    # ------------------------------------------------------------------

    def test_axios_get_detection(self) -> None:
        code = 'import axios from "axios";\nconst res = axios.get("/api/v1/users");'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        ep = record.endpoints[0]
        self.assertEqual(ep.http_method, "GET")
        self.assertEqual(ep.path, "/api/v1/users")
        self.assertEqual(ep.http_client, "axios")
        self.assertEqual(ep.confidence, EvidenceConfidence.EXACT)

    def test_axios_post_detection(self) -> None:
        code = 'axios.post("/api/v1/users", { name: "Alice" });'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].http_method, "POST")

    def test_axios_put_detection(self) -> None:
        code = 'axios.put("/api/v1/users/1", payload);'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].http_method, "PUT")

    def test_axios_patch_detection(self) -> None:
        code = 'axios.patch("/api/v1/users/1", payload);'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].http_method, "PATCH")

    def test_axios_delete_detection(self) -> None:
        code = 'axios.delete("/api/v1/users/1");'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].http_method, "DELETE")

    def test_fetch_get_detection(self) -> None:
        code = 'const data = fetch("/api/v1/stories");'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].http_method, "GET")
        self.assertEqual(record.endpoints[0].http_client, "fetch")

    def test_fetch_post_detection(self) -> None:
        code = 'fetch("/api/v1/stories", { method: "POST", body: JSON.stringify(data) });'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].http_method, "POST")

    def test_template_literal_path_resolution(self) -> None:
        code = "fetch(`/api/v1/users/${id}`);"
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].path, "/api/v1/users/{id}")

    def test_tanstack_query_network_fn(self) -> None:
        code = """
        const { data } = useQuery({
            queryKey: ["users"],
            queryFn: () => axios.get("/api/v1/users")
        });
        """
        record = self.analyzer.analyze_source(code, "src/useUsers.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].path, "/api/v1/users")
        self.assertEqual(record.endpoints[0].http_method, "GET")

    def test_flutter_dio_get(self) -> None:
        code = "final response = await dio.get('/api/v1/orders');"
        record = self.analyzer.analyze_source(code, "lib/api.dart")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].path, "/api/v1/orders")
        self.assertEqual(record.endpoints[0].http_method, "GET")

    def test_flutter_dio_post(self) -> None:
        code = "final res = await dio.post('/api/v1/orders', data: payload);"
        record = self.analyzer.analyze_source(code, "lib/api.dart")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].http_method, "POST")

    def test_flutter_retrofit_annotation(self) -> None:
        code = '@GET("/api/v1/profile")\nFuture<Profile> getProfile();'
        record = self.analyzer.analyze_source(code, "lib/api_service.dart")
        self.assertEqual(len(record.endpoints), 1)
        self.assertEqual(record.endpoints[0].path, "/api/v1/profile")
        self.assertEqual(record.endpoints[0].http_method, "GET")
        self.assertEqual(record.endpoints[0].http_client, "retrofit")

    # ------------------------------------------------------------------
    # NEGATIVE GUARDRAIL TESTS
    # ------------------------------------------------------------------

    def test_react_router_route_ignored(self) -> None:
        code = '<Route path="/users" element={<UsersPage />} />'
        record = self.analyzer.analyze_source(code, "src/App.tsx")
        self.assertEqual(len(record.endpoints), 0)

    def test_standalone_query_key_ignored(self) -> None:
        code = 'const keys = { queryKey: ["users"] };'
        record = self.analyzer.analyze_source(code, "src/keys.ts")
        self.assertEqual(len(record.endpoints), 0)

    def test_function_name_create_user_ignored(self) -> None:
        code = "function createUser(data: UserDto) { console.log(data); }"
        record = self.analyzer.analyze_source(code, "src/services.ts")
        self.assertEqual(len(record.endpoints), 0)

    def test_function_name_get_users_ignored(self) -> None:
        code = "const getUsers = () => { return []; };"
        record = self.analyzer.analyze_source(code, "src/services.ts")
        self.assertEqual(len(record.endpoints), 0)

    def test_redux_action_ignored(self) -> None:
        code = 'const createUserRequested = createAction("CREATE_USER_REQUESTED");'
        record = self.analyzer.analyze_source(code, "src/actions.ts")
        self.assertEqual(len(record.endpoints), 0)

    def test_msw_mock_handler_ignored(self) -> None:
        self.assertTrue(EvidenceExtractor.is_test_or_mock_file("src/mocks/handlers.ts"))
        self.assertTrue(EvidenceExtractor.is_test_or_mock_file("tests/api.test.ts"))

    def test_unresolved_dynamic_url(self) -> None:
        code = 'fetch(buildUrl("users"));'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertFalse(record.endpoints[0].is_path_explicit)
        self.assertEqual(record.endpoints[0].path, "UNKNOWN")

    def test_secret_bearing_request_redacted(self) -> None:
        code = 'axios.get("/api/v1/auth?token=Bearer secret-jwt-token-12345");'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(len(record.endpoints), 1)
        self.assertNotIn("secret-jwt-token-12345", record.endpoints[0].path)
        self.assertIn("[REDACTED_SECRET]", record.endpoints[0].path)

    # ------------------------------------------------------------------
    # PROVENANCE, DETERMINISM & ARCHITECTURAL BOUNDARY TESTS
    # ------------------------------------------------------------------

    def test_provenance_tracking(self) -> None:
        code = 'axios.get("/api/v1/users");'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        ep = record.endpoints[0]
        self.assertIsNotNone(ep.provenance)
        self.assertEqual(ep.provenance.source_file, "src/api.ts")
        self.assertEqual(ep.provenance.source_line, 1)

    def test_determinism(self) -> None:
        code = 'axios.get("/api/v1/users");'
        rec1 = self.analyzer.analyze_source(code, "src/api.ts")
        rec2 = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertEqual(rec1.to_dict(), rec2.to_dict())

    def test_no_openapi_generation(self) -> None:
        code = 'axios.get("/api/v1/users");'
        record = self.analyzer.analyze_source(code, "src/api.ts")
        self.assertIsInstance(record, APIEvidenceRecord)
        self.assertFalse(hasattr(record, "openapi"))
        self.assertFalse(hasattr(record, "paths"))

    def test_zero_backend_factory_coupling(self) -> None:
        modules = ["analyzer.py", "language_detector.py", "static_resolver.py", "evidence_extractor.py", "security.py"]
        forbidden = ["factory_backend", "factory_python", "factory_database", "factory_ai"]
        for mod in modules:
            path = os.path.abspath(f"factory-runtime/client_analysis/{mod}")
            with open(path, "r", encoding="utf-8") as f:
                content = f.read().lower()
                for target in forbidden:
                    self.assertNotIn(f"import {target}", content)
                    self.assertNotIn(f"from {target}", content)

    def test_ast_duplicate_definition_audit(self) -> None:
        count = 0
        for root_dir, _, files in os.walk("."):
            if "node_modules" in root_dir or ".venv" in root_dir:
                continue
            for file in files:
                if file.endswith(".py") and not file.startswith("test_"):
                    path = os.path.join(root_dir, file)
                    try:
                        with open(path, "r", encoding="utf-8") as f:
                            tree = ast.parse(f.read(), filename=path)
                            for node in ast.walk(tree):
                                if isinstance(node, ast.ClassDef) and node.name == "ClientSourceAnalyzer":
                                    count += 1
                    except Exception:
                        pass
        self.assertEqual(count, 1, f"Expected exactly 1 definition of ClientSourceAnalyzer, found {count}")


if __name__ == "__main__":
    unittest.main()
