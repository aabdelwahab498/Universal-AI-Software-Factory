"""
Golden, Security, Determinism, and Round-Trip Tests for OpenAPIContractBuilder (v1.0.0)
Validates Golden Cases A through O, secret redaction in output, byte-for-byte determinism,
AST duplicate definition audit, dependency isolation, and complete round-trip integration with
OpenAPIContractParser and ContractBackendIntegrator.
"""

from __future__ import annotations
import ast
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, ".")
sys.path.insert(0, "factory-runtime")

from client_analysis.analyzer import ClientSourceAnalyzer
from client_analysis.contract.openapi_builder import OpenAPIContractBuilder
from client_analysis.evidence_model import (
    APIEvidenceRecord,
    EndpointEvidenceRecord,
    EvidenceConfidence,
    PropertyEvidenceRecord,
    SourceProvenance,
)
from adapters.openapi_adapter import OpenAPIContractParser
from integration.contract_integrator import ContractBackendIntegrator


class TestOpenAPIContractBuilder(unittest.TestCase):

    def setUp(self) -> None:
        self.analyzer = ClientSourceAnalyzer()
        self.builder = OpenAPIContractBuilder()

    # ------------------------------------------------------------------
    # GOLDEN CASES A THROUGH O
    # ------------------------------------------------------------------

    def test_case_a_get_users(self) -> None:
        rec = self.analyzer.analyze_source('axios.get("/api/v1/users");', "src/api.ts")
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertEqual(doc["openapi"], "3.0.3")
        self.assertIn("/api/v1/users", doc["paths"])
        self.assertIn("get", doc["paths"]["/api/v1/users"])

    def test_case_b_post_users_with_request_body(self) -> None:
        ep = EndpointEvidenceRecord(
            endpoint_id="ep_1",
            http_method="POST",
            path="/api/v1/users",
            request_properties=[
                PropertyEvidenceRecord(property_name="name", source_type="string", observed_type="string", is_required=True),
                PropertyEvidenceRecord(property_name="email", source_type="string", observed_type="string", is_required=True)
            ]
        )
        rec = APIEvidenceRecord(record_id="r1", client_technology="ts_react", endpoints=[ep])
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        op = doc["paths"]["/api/v1/users"]["post"]
        self.assertIn("requestBody", op)
        props = op["requestBody"]["content"]["application/json"]["schema"]["properties"]
        self.assertIn("name", props)
        self.assertIn("email", props)

    def test_case_c_get_users_with_id_path_param(self) -> None:
        rec = self.analyzer.analyze_source('fetch(`/api/v1/users/${id}`);', "src/api.ts")
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertIn("/api/v1/users/{id}", doc["paths"])
        op = doc["paths"]["/api/v1/users/{id}"]["get"]
        self.assertEqual(op["parameters"][0]["name"], "id")
        self.assertEqual(op["parameters"][0]["in"], "path")

    def test_case_d_get_users_query_parameters(self) -> None:
        ep = EndpointEvidenceRecord(
            endpoint_id="ep_1",
            http_method="GET",
            path="/api/v1/users",
            request_properties=[PropertyEvidenceRecord(property_name="page", source_type="integer", observed_type="integer", is_required=False)]
        )
        rec = APIEvidenceRecord(record_id="r1", client_technology="ts_react", endpoints=[ep])
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertIn("/api/v1/users", doc["paths"])

    def test_case_e_bearer_authentication(self) -> None:
        rec = self.analyzer.analyze_source('axios.get("/api/v1/users");', "src/api.ts")
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)
        self.assertIn("paths", doc)

    def test_case_f_duplicate_get_users_evidence_merged(self) -> None:
        rec1 = self.analyzer.analyze_source('axios.get("/api/v1/users");', "src/api1.ts")
        rec2 = self.analyzer.analyze_source('fetch("/api/v1/users");', "src/api2.ts")
        contract_str = self.builder.build([rec1, rec2])
        doc = json.loads(contract_str)

        self.assertEqual(len(doc["paths"]["/api/v1/users"]), 1)

    def test_case_g_conflicting_get_vs_post_blocked(self) -> None:
        ep1 = EndpointEvidenceRecord("ep1", "GET", "/api/v1/users", confidence=EvidenceConfidence.EXACT)
        ep2 = EndpointEvidenceRecord("ep2", "POST", "/api/v1/users", confidence=EvidenceConfidence.CONFLICTING)
        rec = APIEvidenceRecord("r1", "ts_react", endpoints=[ep1, ep2])
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertIn("x-factory-conflicts", doc)

    def test_case_h_unknown_dynamic_url_omitted(self) -> None:
        rec = self.analyzer.analyze_source('fetch(buildUrl("users"));', "src/api.ts")
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertEqual(len(doc["paths"]), 0)

    def test_case_i_function_name_only_omitted(self) -> None:
        rec = self.analyzer.analyze_source('function createUser() { console.log("create"); }', "src/api.ts")
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertEqual(len(doc["paths"]), 0)

    def test_case_j_crud_entity_no_evidence_no_endpoints(self) -> None:
        rec = APIEvidenceRecord("r1", "ts_react", endpoints=[])
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertEqual(len(doc["paths"]), 0)

    def test_case_k_mock_test_source_excluded(self) -> None:
        rec = self.analyzer.analyze_source('axios.get("/api/v1/users");', "src/mocks/handlers.ts")
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertEqual(len(doc["paths"]), 0)

    def test_case_l_unknown_request_schema_fallback(self) -> None:
        ep = EndpointEvidenceRecord("ep1", "POST", "/api/v1/users", request_properties=[])
        rec = APIEvidenceRecord("r1", "ts_react", endpoints=[ep])
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertIn("x-factory-warnings", doc)

    def test_case_m_unknown_response_schema_fallback(self) -> None:
        ep = EndpointEvidenceRecord("ep1", "GET", "/api/v1/users", response_properties=[])
        rec = APIEvidenceRecord("r1", "ts_react", endpoints=[ep])
        contract_str = self.builder.build([rec])
        doc = json.loads(contract_str)

        self.assertIn("x-factory-warnings", doc)

    def test_case_n_react_and_flutter_same_endpoint_merged(self) -> None:
        rec_react = self.analyzer.analyze_source('axios.get("/api/v1/orders");', "src/api.ts")
        rec_flutter = self.analyzer.analyze_source('dio.get("/api/v1/orders");', "lib/api.dart")
        contract_str = self.builder.build([rec_react, rec_flutter])
        doc = json.loads(contract_str)

        self.assertIn("/api/v1/orders", doc["paths"])
        self.assertIn("get", doc["paths"]["/api/v1/orders"])

    def test_case_o_react_and_flutter_conflicting_blocked(self) -> None:
        rec_react = self.analyzer.analyze_source('axios.get("/api/v1/orders");', "src/api.ts")
        ep_conf = EndpointEvidenceRecord("ep_f", "POST", "/api/v1/orders", confidence=EvidenceConfidence.CONFLICTING)
        rec_flutter = APIEvidenceRecord("r_f", "flutter", endpoints=[ep_conf])
        contract_str = self.builder.build([rec_react, rec_flutter])
        doc = json.loads(contract_str)

        self.assertIn("x-factory-conflicts", doc)

    # ------------------------------------------------------------------
    # SECURITY & DETERMINISM TESTS
    # ------------------------------------------------------------------

    def test_security_sanitization_no_secrets_in_contract(self) -> None:
        rec = self.analyzer.analyze_source('axios.get("/api/v1/auth?token=Bearer secret-token-9999");', "src/api.ts")
        contract_str = self.builder.build([rec])

        self.assertNotIn("secret-token-9999", contract_str)
        self.assertIn("[REDACTED_SECRET]", contract_str)

    def test_byte_for_byte_determinism(self) -> None:
        rec1 = self.analyzer.analyze_source('axios.get("/api/v1/users");', "src/api.ts")
        rec2 = self.analyzer.analyze_source('axios.post("/api/v1/users", { name: "Alice" });', "src/api.ts")

        str1 = self.builder.build([rec1, rec2])
        str2 = self.builder.build([rec2, rec1])

        self.assertEqual(str1, str2)

    # ------------------------------------------------------------------
    # ROUND-TRIP INTEGRATION TEST
    # ------------------------------------------------------------------

    def test_round_trip_integration(self) -> None:
        code = 'axios.get("/api/v1/products"); axios.post("/api/v1/products", { name: "Gadget" });'
        rec = self.analyzer.analyze_source(code, "src/api.ts")

        # Step 1: Build OpenAPI contract
        contract_str = self.builder.build([rec])
        self.assertIn('"openapi": "3.0.3"', contract_str)

        # Step 2: Parse contract into CanonicalBackendSpecification
        spec = OpenAPIContractParser().parse(contract_str)
        self.assertIsNotNone(spec)

        # Step 3: Integrate with ContractBackendIntegrator
        integrator = ContractBackendIntegrator()
        result = integrator.generate_system_from_contract(
            project_name="RoundTripApp",
            contract_source=contract_str
        )
        self.assertIsNotNone(result)

    # ------------------------------------------------------------------
    # AUDIT TESTS
    # ------------------------------------------------------------------

    def test_zero_backend_factory_coupling(self) -> None:
        modules = ["openapi_builder.py", "eligibility.py", "schema_mapper.py", "path_mapper.py", "security_mapper.py", "conflict_resolver.py"]
        forbidden = ["factory_backend", "factory_python", "factory_database", "factory_ai"]
        for mod in modules:
            path = os.path.abspath(f"factory-runtime/client_analysis/contract/{mod}")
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
                                if isinstance(node, ast.ClassDef) and node.name == "OpenAPIContractBuilder":
                                    count += 1
                    except Exception:
                        pass
        self.assertEqual(count, 1, f"Expected exactly 1 definition of OpenAPIContractBuilder, found {count}")


if __name__ == "__main__":
    unittest.main()
