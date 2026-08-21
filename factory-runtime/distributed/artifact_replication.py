"""
Artifact Replication (v0.15.0)
Replicates generated code, specifications, knowledge snapshots, and execution artifacts across nodes.
"""

import time
from typing import Dict, Any, List, Optional
from .replication_manager import ReplicationManager


class ArtifactReplication:
    """
    Manages multi-node storage and replication of software factory artifacts.
    """

    def __init__(self, replication_manager: Optional[ReplicationManager] = None):
        self.replication_manager: ReplicationManager = replication_manager or ReplicationManager()
        self.artifacts_catalog: Dict[str, Dict[str, Any]] = {}

    def replicate_artifact(
        self,
        artifact_id: str,
        artifact_type: str,
        content: str,
        target_nodes: List[str]
    ) -> Dict[str, Any]:
        """Replicates software artifact content to target nodes."""
        status = self.replication_manager.replicate_state(
            key=f"artifact_{artifact_id}",
            value={"type": artifact_type, "content": content},
            target_node_ids=target_nodes
        )

        record = {
            "artifact_id": artifact_id,
            "artifact_type": artifact_type,
            "size_bytes": len(content.encode("utf-8")),
            "target_nodes": target_nodes,
            "status": "REPLICATED" if status.get("in_sync") else "PARTIAL",
            "timestamp": time.time()
        }
        self.artifacts_catalog[artifact_id] = record
        return record

    def get_artifact_status(self, artifact_id: str) -> Optional[Dict[str, Any]]:
        """Returns replication status for an artifact."""
        return self.artifacts_catalog.get(artifact_id)
