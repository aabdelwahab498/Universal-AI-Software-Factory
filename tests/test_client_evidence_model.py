"""
Unit and Forensic Safety Tests for Client API Evidence Model (v1.0.0)
Validates EvidenceConfidence, SourceProvenance, PropertyEvidenceRecord, EndpointEvidenceRecord,
APIEvidenceRecord, secret redaction, determinism, immutability, technology neutrality,
AST uniqueness, and zero backend-factory coupling.
"""

from __future__ import annotations
import ast
import os
import sys
import unittest

sys.path.insert(0, ".")
sys.path.insert(0, "factory-runtime")

from client_analysis.evidence_model import (
    EvidenceConfidence,
    SourceProvenance,
    PropertyEvidenceRecord,
    EndpointEvidenceRecord,
    APIEvidenceRecord,
    redact_secret_string,
)


class TestClientAPIEvidenceModel(unittest.TestCase):

    def setUp(self) -> None:
        self.prov_react = SourceProvenance(
            source_technology="typescript",
            source_file="src/api/users.ts",
            source_line=42,
            source_column=10,
            symbol_name="fetchUsers",
            evidence_kind="call_expression",
            framework="react"
        )
        self.prov_flutter = SourceProvenance(
            source_technology="dart",
            source_file="lib/core/api/user_service.dart",
            source_line=71,
            symbol_name="UserService.get",
            evidence_kind="retrofit_annotation",
            framework="flutter"
        )

    def test_evidence_confidence_enum(self) -> None:
        values = [c.value for c in EvidenceConfidence]
        expected = ["EXACT", "HIGH_CONFIDENCE", "PARTIAL", "INFERRED", "UNKNOWN", "CONFLICTING"]
        self.assertEqual(values, expected)

    def test_source_provenance_creation(self) -> None:
        p = SourceProvenance(source_technology="dart", source_file="lib/main.dart")
        self.assertEqual(p.source_technology, "dart")
        self.assertIsNone(p.source_line)
        self.assertEqual(p.framework, "")

    def test_exact_endpoint_evidence(self) -> None:
        ep = EndpointEvidenceRecord(
            endpoint_id="ep_001",
            http_method="GET",
            path="/api/v1/users/{id}",
            is_path_explicit=True,
            http_client="axios",
            provenance=self.prov_react,
            confidence=EvidenceConfidence.EXACT
        )
        self.assertEqual(ep.http_method, "GET")
        self.assertEqual(ep.path, "/api/v1/users/{id}")
        self.assertEqual(ep.confidence, EvidenceConfidence.EXACT)

    def test_inferred_endpoint_evidence(self) -> None:
        ep = EndpointEvidenceRecord(
            endpoint_id="ep_002",
            http_method="POST",
            path="/users",
            is_path_explicit=False,
            provenance=self.prov_react,
            confidence=EvidenceConfidence.INFERRED
        )
        self.assertFalse(ep.is_path_explicit)
        self.assertEqual(ep.confidence, EvidenceConfidence.INFERRED)

    def test_partial_endpoint_evidence(self) -> None:
        ep = EndpointEvidenceRecord(
            endpoint_id="ep_003",
            http_method="UNKNOWN",
            path="/api/v1/stories",
            confidence=EvidenceConfidence.PARTIAL
        )
        self.assertEqual(ep.confidence, EvidenceConfidence.PARTIAL)

    def test_conflicting_evidence_representation(self) -> None:
        ep = EndpointEvidenceRecord(
            endpoint_id="ep_004",
            http_method="GET",
            path="/api/v1/stories/{id}",
            confidence=EvidenceConfidence.CONFLICTING,
            conflicting_sources=[self.prov_react, self.prov_flutter]
        )
        self.assertEqual(ep.confidence, EvidenceConfidence.CONFLICTING)
        self.assertEqual(len(ep.conflicting_sources), 2)

    def test_property_evidence_record(self) -> None:
        prop = PropertyEvidenceRecord(
            property_name="userId",
            source_type="string",
            observed_type="string",
            is_required=True,
            provenance=self.prov_react,
            confidence=EvidenceConfidence.EXACT
        )
        self.assertEqual(prop.property_name, "userId")
        self.assertTrue(prop.is_required)

    def test_api_evidence_aggregation(self) -> None:
        prop = PropertyEvidenceRecord("id", "string", "string", is_required=True)
        ep = EndpointEvidenceRecord("ep_1", "GET", "/api/v1/products", request_properties=[prop])
        agg = APIEvidenceRecord(
            record_id="rec_001",
            client_technology="react_typescript",
            endpoints=[ep],
            properties=[prop],
            confidence=EvidenceConfidence.EXACT
        )
        self.assertEqual(agg.record_id, "rec_001")
        self.assertEqual(len(agg.endpoints), 1)

    def test_deterministic_representation(self) -> None:
        ep1 = EndpointEvidenceRecord("ep_1", "GET", "/api/v1/users", error_codes=[404, 400, 500])
        ep2 = EndpointEvidenceRecord("ep_1", "GET", "/api/v1/users", error_codes=[500, 400, 404])
        self.assertEqual(ep1.to_dict()["error_codes"], [400, 404, 500])
        self.assertEqual(ep1.to_dict(), ep2.to_dict())

    def test_immutability(self) -> None:
        p = SourceProvenance("typescript", "src/api.ts")
        with self.assertRaises(AttributeError):
            p.source_file = "src/other.ts"  # Dataclass is frozen

    def test_secret_redaction(self) -> None:
        # Secret in path or property_name
        secret_path = "/api/v1/auth?token=Bearer super-secret-jwt-token-12345"
        ep = EndpointEvidenceRecord(
            endpoint_id="ep_sec",
            http_method="GET",
            path=secret_path,
            auth_scheme="Bearer secret-token-abcdef"
        )
        self.assertNotIn("super-secret-jwt-token-12345", ep.path)
        self.assertNotIn("secret-token-abcdef", ep.auth_scheme)
        self.assertIn("[REDACTED_SECRET]", ep.path)

        # Direct function test
        self.assertEqual(redact_secret_string("Bearer abcdef123456"), "[REDACTED_SECRET]")

    def test_technology_neutrality(self) -> None:
        technologies = ["typescript", "dart", "csharp", "cpp"]
        records = [SourceProvenance(tech, f"file.{tech}") for tech in technologies]
        self.assertEqual(len(records), 4)

    def test_zero_backend_factory_coupling(self) -> None:
        file_path = os.path.abspath("factory-runtime/client_analysis/evidence_model.py")
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().lower()
            forbidden = ["factory_backend", "factory_python", "factory_database", "factory_ai", "factory_frontend", "factory_mobile"]
            for target in forbidden:
                self.assertNotIn(f"import {target}", content)
                self.assertNotIn(f"from {target}", content)

    def test_ast_duplicate_definition_audit(self) -> None:
        classes_to_check = {
            "EvidenceConfidence": 0,
            "SourceProvenance": 0,
            "PropertyEvidenceRecord": 0,
            "EndpointEvidenceRecord": 0,
            "APIEvidenceRecord": 0
        }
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
                                if isinstance(node, ast.ClassDef) and node.name in classes_to_check:
                                    classes_to_check[node.name] += 1
                    except Exception:
                        pass
        for class_name, count in classes_to_check.items():
            self.assertEqual(count, 1, f"Expected exactly 1 definition of {class_name}, found {count}")


if __name__ == "__main__":
    unittest.main()
