"""
Semantic Persistence Architecture (v1.0.0)
Provides JSON serialization, deserialization, caching, and snapshot management for SemanticProjectModel data.
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, Any, Optional
from mobile_factory.models.semantic_models import (
    SemanticProjectModel, ClassSemanticInfo, FieldSemanticInfo, MethodSemanticInfo,
    TypeSemanticInfo, InheritanceRelation, DependencyRelation, UsageRelation,
    ArchitectureNode, ArchitectureEdge, SemanticGraph
)
from mobile_factory.core.exceptions import MobileFactoryError


class SemanticGraphSerializer:
    """Serializer converting SemanticProjectModel instances to versioned JSON dictionaries."""

    def serialize(self, model: SemanticProjectModel) -> Dict[str, Any]:
        """Serializes a SemanticProjectModel into a versioned dictionary payload."""
        return {
            "project_name": model.project_name,
            "schema_version": "1.0",
            "classes": {k: v.to_dict() for k, v in model.classes.items()},
            "inheritance_relations": [r.to_dict() for r in model.inheritance_relations],
            "dependency_relations": [d.to_dict() for d in model.dependency_relations],
            "usage_relations": [u.to_dict() for u in model.usage_relations],
            "detected_framework_signals": model.detected_framework_signals,
            "architecture_graph": model.architecture_graph.to_dict()
        }


class SemanticGraphDeserializer:
    """Deserializer constructing SemanticProjectModel instances from JSON dictionaries."""

    def deserialize(self, data: Dict[str, Any]) -> SemanticProjectModel:
        """Deserializes a versioned JSON dictionary payload into a SemanticProjectModel."""
        project_name = data.get("project_name", "unnamed_project")
        schema_ver = data.get("schema_version", "1.0")

        if schema_ver != "1.0":
            raise MobileFactoryError(f"Unsupported semantic snapshot schema version: {schema_ver}")

        # Reconstruct classes
        classes: Dict[str, ClassSemanticInfo] = {}
        for name, cdict in data.get("classes", {}).items():
            ext_type = TypeSemanticInfo(name=cdict["extends_type"]["name"]) if cdict.get("extends_type") else None
            impl_types = [TypeSemanticInfo(name=t["name"]) for t in cdict.get("implements_types", [])]
            mix_types = [TypeSemanticInfo(name=m["name"]) for m in cdict.get("mixin_types", [])]

            fields = [FieldSemanticInfo(name=f["name"], is_final=f.get("is_final", False), is_static=f.get("is_static", False)) for f in cdict.get("fields", [])]
            methods = [MethodSemanticInfo(name=m["name"], is_static=m.get("is_static", False)) for m in cdict.get("methods", [])]

            classes[name] = ClassSemanticInfo(
                name=name,
                kind=cdict.get("kind", "CLASS"),
                file_path=cdict.get("file_path", ""),
                is_abstract=cdict.get("is_abstract", False),
                is_sealed=cdict.get("is_sealed", False),
                extends_type=ext_type,
                implements_types=impl_types,
                mixin_types=mix_types,
                fields=fields,
                methods=methods,
                annotations=cdict.get("annotations", []),
                framework_signals=cdict.get("framework_signals", [])
            )

        # Reconstruct relations
        inheritance = [InheritanceRelation(**r) for r in data.get("inheritance_relations", [])]
        dependencies = [DependencyRelation(**d) for d in data.get("dependency_relations", [])]
        usages = [UsageRelation(**u) for u in data.get("usage_relations", [])]

        # Reconstruct graph
        gdata = data.get("architecture_graph", {})
        graph = SemanticGraph(suggested_architecture=gdata.get("suggested_architecture", "UNKNOWN"))
        for nid, ndict in gdata.get("nodes", {}).items():
            graph.nodes[nid] = ArchitectureNode(
                node_id=ndict["node_id"],
                name=ndict["name"],
                layer=ndict["layer"],
                semantic_kind=ndict["semantic_kind"],
                framework_signals=ndict.get("framework_signals", [])
            )
        for edict in gdata.get("edges", []):
            graph.edges.append(ArchitectureEdge(**edict))

        return SemanticProjectModel(
            project_name=project_name,
            classes=classes,
            inheritance_relations=inheritance,
            dependency_relations=dependencies,
            usage_relations=usages,
            detected_framework_signals=data.get("detected_framework_signals", []),
            architecture_graph=graph
        )


class SemanticCacheManager:
    """Cache manager providing in-memory and disk caching for SemanticProjectModel instances."""

    def __init__(self) -> None:
        self._memory_cache: Dict[str, SemanticProjectModel] = {}

    def get(self, cache_key: str) -> Optional[SemanticProjectModel]:
        """Retrieves model from in-memory cache."""
        return self._memory_cache.get(cache_key)

    def put(self, cache_key: str, model: SemanticProjectModel) -> None:
        """Puts model into in-memory cache."""
        self._memory_cache[cache_key] = model

    def clear(self) -> None:
        """Clears in-memory cache."""
        self._memory_cache.clear()


class SemanticSnapshotManager:
    """Snapshot manager persisting semantic_snapshot.json files to disk."""

    def __init__(
        self,
        serializer: Optional[SemanticGraphSerializer] = None,
        deserializer: Optional[SemanticGraphDeserializer] = None
    ) -> None:
        self.serializer = serializer or SemanticGraphSerializer()
        self.deserializer = deserializer or SemanticGraphDeserializer()

    def save_snapshot(self, model: SemanticProjectModel, snapshot_path: Path) -> None:
        """Saves a SemanticProjectModel snapshot to disk as JSON."""
        data = self.serializer.serialize(model)
        snapshot_path.parent.mkdir(parents=True, exist_ok=True)
        with open(snapshot_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def load_snapshot(self, snapshot_path: Path) -> SemanticProjectModel:
        """Loads a SemanticProjectModel snapshot from a JSON disk file."""
        if not snapshot_path.exists():
            raise MobileFactoryError(f"Snapshot file '{snapshot_path}' not found.")
        with open(snapshot_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return self.deserializer.deserialize(data)
