"""
OpenAPI Schema Mapper & Component Generator (v1.0.0)
Maps observed client payload/DTO properties to OpenAPI 3.0.3 schema objects and components.
"""

from __future__ import annotations
from typing import Dict, List, Any, Tuple

from ..evidence_model import PropertyEvidenceRecord


class SchemaMapper:
    """
    Maps property evidence records to OpenAPI 3.0.3 schema structures.
    """

    @staticmethod
    def map_data_type(type_name: Any) -> Dict[str, Any]:
        """
        Maps source data types (string, number, boolean, int) to OpenAPI schema types.
        """
        if not isinstance(type_name, str):
            t = "string"
        else:
            t = type_name.lower()

        if t in ["string", "str"]:
            return {"type": "string"}
        if t in ["number", "float", "double"]:
            return {"type": "number"}
        if t in ["integer", "int"]:
            return {"type": "integer"}
        if t in ["boolean", "bool"]:
            return {"type": "boolean"}
        if t in ["array", "list"]:
            return {"type": "array", "items": {"type": "string"}}
        return {"type": "string"}

    @classmethod
    def build_object_schema(cls, properties: List[PropertyEvidenceRecord]) -> Tuple[Dict[str, Any], List[str]]:
        """
        Builds an OpenAPI object schema dict from property records.
        Returns (schema_dict, warnings).
        """
        warnings: List[str] = []
        if not properties:
            warnings.append("payload schema shape unknown; generated generic object schema")
            return ({"type": "object"}, warnings)

        props_dict: Dict[str, Any] = {}
        required_list: List[str] = []

        for p in sorted(properties, key=lambda x: x.property_name):
            data_type = getattr(p, "observed_type", None) or getattr(p, "source_type", "string")
            props_dict[p.property_name] = cls.map_data_type(data_type)
            if getattr(p, "is_required", False):
                required_list.append(p.property_name)

        schema: Dict[str, Any] = {
            "type": "object",
            "properties": props_dict
        }
        if required_list:
            schema["required"] = sorted(required_list)

        return (schema, warnings)
