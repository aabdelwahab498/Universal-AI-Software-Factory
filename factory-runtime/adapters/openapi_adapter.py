"""
Canonical OpenAPI Contract Adapter (v1.0.0)
Parses OpenAPI 3.x specifications (JSON/YAML/Dict) into CanonicalBackendSpecification
and supplies technology-neutral DomainEntity and ServiceEndpoint models to Backend Factories.
"""

from __future__ import annotations
import json
import os
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Union

from mobile_factory.code_generation.models import DomainEntity, DomainEntityField
from mobile_factory.integration_engine.models import ServiceEndpoint


@dataclass
class CanonicalBackendSpecification:
    """
    Technology-neutral specification produced from an API contract (OpenAPI 3.x).
    Exposes .entities directly compatible with factory_backend, factory_python, and factory_database.
    """
    entities: List[DomainEntity] = field(default_factory=list)
    endpoints: List[ServiceEndpoint] = field(default_factory=list)
    security_spec: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class OpenAPIContractParser:
    """
    Parser translating OpenAPI 3.x documents into CanonicalBackendSpecification.
    """

    def parse(self, source: Union[Dict[str, Any], str]) -> CanonicalBackendSpecification:
        """
        Parses an OpenAPI spec provided as a dictionary, raw JSON/YAML string, or file path.

        Returns:
            CanonicalBackendSpecification instance.
        """
        spec_dict = self._load_spec_dict(source)
        self._validate_version(spec_dict)

        schemas = self._extract_schemas(spec_dict)
        resolved_schemas = self._resolve_local_refs(schemas)

        entities = self._build_domain_entities(resolved_schemas)
        endpoints = self._extract_endpoints(spec_dict)
        security_spec = self._extract_security(spec_dict)

        metadata = {
            "title": spec_dict.get("info", {}).get("title", "Generated API"),
            "version": spec_dict.get("info", {}).get("version", "1.0.0"),
            "description": spec_dict.get("info", {}).get("description", ""),
            "openapi": spec_dict.get("openapi", "3.0.3")
        }

        return CanonicalBackendSpecification(
            entities=entities,
            endpoints=endpoints,
            security_spec=security_spec,
            metadata=metadata
        )

    def _load_spec_dict(self, source: Union[Dict[str, Any], str]) -> Dict[str, Any]:
        if isinstance(source, dict):
            return source
        if isinstance(source, str):
            # Check if source is a file path
            if os.path.exists(source) and os.path.isfile(source):
                with open(source, "r", encoding="utf-8") as f:
                    content = f.read()
            else:
                content = source

            # 1. Attempt standard JSON parse
            content_trimmed = content.strip()
            if content_trimmed.startswith("{") and content_trimmed.endswith("}"):
                try:
                    return json.loads(content)
                except Exception as e:
                    raise ValueError(f"Failed to parse JSON OpenAPI specification: {e}")


            parsed_yaml = self._fallback_yaml_parse(content)
            if isinstance(parsed_yaml, dict) and "openapi" in parsed_yaml:
                return parsed_yaml

            raise ValueError("Provided OpenAPI specification string is neither valid JSON nor valid YAML.")

        raise ValueError(f"Unsupported OpenAPI specification source type: {type(source)}")

    def _fallback_yaml_parse(self, text: str) -> Dict[str, Any]:
        """Minimal zero-dependency YAML parser for OpenAPI YAML documents."""
        root: Dict[str, Any] = {}
        stack: List[tuple[int, Any, Optional[str]]] = [(-1, root, None)]

        lines = text.splitlines()
        for line in lines:
            comment_idx = line.find("#")
            if comment_idx != -1:
                line = line[:comment_idx]

            raw_line = line.rstrip()
            if not raw_line or raw_line.strip() == "---":
                continue

            indent = len(raw_line) - len(raw_line.lstrip())
            content = raw_line.strip()

            while stack and stack[-1][0] >= indent:
                stack.pop()

            parent_container = stack[-1][1]
            parent_key = stack[-1][2]

            if content.startswith("- "):
                item_content = content[2:].strip()
                target_list: List[Any] = []

                if isinstance(parent_container, dict) and parent_key:
                    if not isinstance(parent_container.get(parent_key), list):
                        parent_container[parent_key] = []
                    target_list = parent_container[parent_key]
                elif isinstance(parent_container, list):
                    target_list = parent_container

                if ":" in item_content:
                    k, v = item_content.split(":", 1)
                    k_str = k.strip().strip("\"'")
                    v_val = self._parse_scalar_val(v.strip())
                    elem_dict: Dict[str, Any] = {k_str: v_val}
                    target_list.append(elem_dict)
                    stack.append((indent, elem_dict, k_str))
                else:
                    target_list.append(self._parse_scalar_val(item_content))

            elif ":" in content:
                key_part, val_part = content.split(":", 1)
                key = key_part.strip().strip("\"'")
                val_str = val_part.strip()

                if not val_str:
                    new_dict: Dict[str, Any] = {}
                    if isinstance(parent_container, dict):
                        parent_container[key] = new_dict
                    stack.append((indent, new_dict, key))
                else:
                    parsed_val = self._parse_scalar_val(val_str)
                    if isinstance(parent_container, dict):
                        parent_container[key] = parsed_val

        return root

    def _parse_scalar_val(self, val_str: str) -> Any:
        v = val_str.strip().strip("\"'")
        if v.lower() == "true":
            return True
        if v.lower() == "false":
            return False
        if v.isdigit():
            return int(v)
        return v

    def _validate_version(self, spec_dict: Dict[str, Any]) -> None:
        version = spec_dict.get("openapi")
        if not version or not isinstance(version, str):
            raise ValueError("Invalid OpenAPI document: missing required 'openapi' version field.")
        if not (version.startswith("3.0") or version.startswith("3.1")):
            raise ValueError(f"Unsupported OpenAPI version: '{version}'. Only OpenAPI 3.0.x and 3.1.x are supported.")

    def _extract_schemas(self, spec_dict: Dict[str, Any]) -> Dict[str, Any]:
        return spec_dict.get("components", {}).get("schemas", {})

    def _resolve_local_refs(self, schemas: Dict[str, Any]) -> Dict[str, Any]:
        """Resolves local #/components/schemas/{SchemaName} references."""
        resolved: Dict[str, Any] = {}

        def resolve_value(val: Any) -> Any:
            if isinstance(val, dict):
                if "$ref" in val and isinstance(val["$ref"], str):
                    ref_path = val["$ref"]
                    if ref_path.startswith("#/components/schemas/"):
                        ref_name = ref_path.split("/")[-1]
                        if ref_name in schemas:
                            target = schemas[ref_name]
                            return {
                                "type": target.get("type", "object"),
                                "$ref_name": ref_name,
                                "description": target.get("description", "")
                            }
                        else:
                            raise ValueError(f"Broken local reference: '{ref_path}' not found in components.schemas.")
                    else:
                        raise ValueError(f"Unsupported non-local $ref path: '{ref_path}'. Only local schema references are supported.")
                return {k: resolve_value(v) for k, v in val.items()}
            elif isinstance(val, list):
                return [resolve_value(item) for item in val]
            return val

        for name, schema_def in schemas.items():
            resolved[name] = resolve_value(schema_def)

        return resolved

    def _build_domain_entities(self, schemas: Dict[str, Any]) -> List[DomainEntity]:
        entities: List[DomainEntity] = []

        for name, schema in schemas.items():
            if not isinstance(schema, dict):
                continue

            properties = schema.get("properties", {})
            required_list = schema.get("required", [])
            description = schema.get("description", "")

            fields: List[DomainEntityField] = []
            for prop_name, prop_def in properties.items():
                if not isinstance(prop_def, dict):
                    prop_def = {}

                field_type = self._map_openapi_type_to_domain(
                    prop_def.get("type", "string"),
                    prop_def.get("format")
                )
                is_required = prop_name in required_list
                is_pk = (prop_name.lower() == "id") or prop_def.get("x-primary-key", False)
                prop_desc = prop_def.get("description", "")

                fields.append(DomainEntityField(
                    field_name=prop_name,
                    field_type=field_type,
                    is_required=is_required,
                    is_primary_key=is_pk,
                    description=prop_desc
                ))

            entities.append(DomainEntity(
                entity_name=name,
                fields=fields,
                description=description
            ))

        return entities

    def _map_openapi_type_to_domain(self, oa_type: str, format_str: Optional[str] = None) -> str:
        if format_str == "uuid":
            return "uuid"
        if format_str in ("date-time", "date"):
            return "datetime"

        if oa_type == "integer":
            return "int"
        if oa_type == "number":
            return "double"
        if oa_type == "boolean":
            return "bool"
        if oa_type == "array":
            return "string"
        if oa_type == "object":
            return "string"

        return "string"

    def _extract_endpoints(self, spec_dict: Dict[str, Any]) -> List[ServiceEndpoint]:
        endpoints: List[ServiceEndpoint] = []
        paths = spec_dict.get("paths", {})

        for path_key, methods in paths.items():
            if not isinstance(methods, dict):
                continue
            for method, details in methods.items():
                if method.lower() not in ("get", "post", "put", "patch", "delete"):
                    continue

                if not isinstance(details, dict):
                    details = {}

                summary = details.get("summary") or details.get("description") or f"{method.upper()} {path_key}"
                auth_req = bool(details.get("security", spec_dict.get("security", [])))

                req_dto = ""
                req_body = details.get("requestBody", {})
                if isinstance(req_body, dict):
                    content = req_body.get("content", {})
                    json_media = content.get("application/json", {})
                    ref = json_media.get("schema", {}).get("$ref", "")
                    if ref:
                        req_dto = ref.split("/")[-1]

                res_dto = ""
                responses = details.get("responses", {})
                ok_res = responses.get("200") or responses.get("201") or responses.get("default", {})
                if isinstance(ok_res, dict):
                    content = ok_res.get("content", {})
                    json_media = content.get("application/json", {})
                    ref = json_media.get("schema", {}).get("$ref", "")
                    if ref:
                        res_dto = ref.split("/")[-1]

                endpoints.append(ServiceEndpoint(
                    path=path_key,
                    http_method=method.upper(),
                    request_dto=req_dto,
                    response_dto=res_dto,
                    auth_required=auth_req,
                    description=summary
                ))

        return endpoints

    def _extract_security(self, spec_dict: Dict[str, Any]) -> Dict[str, Any]:
        schemes = spec_dict.get("components", {}).get("securitySchemes", {})
        global_sec = spec_dict.get("security", [])
        return {
            "security_schemes": schemes,
            "global_security": global_sec
        }
