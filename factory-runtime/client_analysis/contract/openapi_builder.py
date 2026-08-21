"""
Canonical OpenAPI 3.0.3 Contract Builder (v1.0.0)
Converts technology-neutral APIEvidenceRecord objects into canonical, deterministic OpenAPI 3.0.3 YAML contracts.
Guarantees 100% parseability by OpenAPIContractParser and ContractBackendIntegrator without third-party dependencies.
"""

from __future__ import annotations
import json
from typing import Dict, List, Any

from ..evidence_model import APIEvidenceRecord
from .conflict_resolver import ConflictResolver
from .path_mapper import PathMapper
from .schema_mapper import SchemaMapper
from .security_mapper import SecurityMapper


class OpenAPIContractBuilder:
    """
    Main OpenAPI Contract Builder entrypoint.
    """

    def __init__(self, title: str = "Client Canonical API Spec", version: str = "1.0.0") -> None:
        self.title = title
        self.version = version

    def build_to_dict(self, evidence_records: List[APIEvidenceRecord]) -> Dict[str, Any]:
        """
        Transforms evidence records into a canonical OpenAPI 3.0.3 dictionary.
        """
        endpoints, conflicts = ConflictResolver.resolve_endpoints(evidence_records)

        paths_dict: Dict[str, Any] = {}
        has_bearer = False
        all_warnings: List[str] = []

        for ep in sorted(endpoints, key=lambda e: (PathMapper.normalize_path(e.path), e.http_method.upper())):
            norm_path = PathMapper.normalize_path(ep.path)
            method = ep.http_method.lower()

            if norm_path not in paths_dict:
                paths_dict[norm_path] = {}

            path_params = PathMapper.extract_path_parameters(norm_path)
            resp_schema, resp_warns = SchemaMapper.build_object_schema(ep.response_properties)
            all_warnings.extend(resp_warns)

            operation_id = f"{method}{norm_path.replace('/', '_').replace('{', '').replace('}', '').title().replace('_', '')}"

            operation: Dict[str, Any] = {
                "summary": f"{method.upper()} {norm_path}",
                "operationId": operation_id,
                "responses": {
                    "200": {
                        "description": "Success",
                        "content": {
                            "application/json": {
                                "schema": resp_schema
                            }
                        }
                    }
                }
            }

            if path_params:
                operation["parameters"] = path_params

            if method in ["post", "put", "patch"]:
                req_schema, req_warns = SchemaMapper.build_object_schema(ep.request_properties)
                all_warnings.extend(req_warns)
                operation["requestBody"] = {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": req_schema
                        }
                    }
                }

            if ep.provenance:
                operation["x-factory-provenance"] = {
                    "source_file": ep.provenance.source_file or "unknown",
                    "source_line": ep.provenance.source_line or 1,
                    "confidence": ep.confidence.value,
                    "client_technology": ep.provenance.source_technology or "unknown"
                }

            paths_dict[norm_path][method] = operation

        sec_schemes, sec_reqs = SecurityMapper.build_security_schemes(has_bearer)

        doc: Dict[str, Any] = {
            "openapi": "3.0.3",
            "info": {
                "title": self.title,
                "version": self.version,
                "description": "Canonical OpenAPI contract generated from client API evidence."
            },
            "paths": paths_dict
        }

        if sec_schemes:
            doc["components"] = {"securitySchemes": sec_schemes}
            doc["security"] = sec_reqs

        if conflicts:
            doc["x-factory-conflicts"] = conflicts

        if all_warnings:
            doc["x-factory-warnings"] = sorted(set(all_warnings))

        sanitized_doc = SecurityMapper.sanitize_contract_data(doc)
        return sanitized_doc

    def build_to_json(self, evidence_records: List[APIEvidenceRecord]) -> str:
        """
        Returns a deterministic, formatted OpenAPI 3.0.3 JSON string (valid YAML/OpenAPI).
        """
        doc_dict = self.build_to_dict(evidence_records)
        return json.dumps(doc_dict, indent=2, sort_keys=True)

    def build(self, evidence_records: List[APIEvidenceRecord]) -> str:
        """
        Returns a deterministic OpenAPI 3.0.3 specification string.
        JSON string output is valid OpenAPI 3.0.3 specification.
        """
        return self.build_to_json(evidence_records)
