import uuid
from enum import Enum
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional, Set

from .execution import TaskStatus

class NodePriority(int, Enum):
    LOW = 25
    MEDIUM = 50
    HIGH = 75
    CRITICAL = 100

@dataclass
class WorkflowNode:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    agent: str = "factory-orchestrator-agent"
    dependencies: List[str] = field(default_factory=list)
    capabilities: List[str] = field(default_factory=list)
    priority: NodePriority = NodePriority.MEDIUM
    estimated_duration: float = 60.0
    retry_policy: Dict[str, Any] = field(default_factory=lambda: {"max_retries": 3, "backoff_factor": 1.5})
    status: TaskStatus = TaskStatus.PENDING
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "agent": self.agent,
            "dependencies": self.dependencies,
            "capabilities": self.capabilities,
            "priority": self.priority.value if isinstance(self.priority, NodePriority) else self.priority,
            "estimated_duration": self.estimated_duration,
            "retry_policy": self.retry_policy,
            "status": self.status.value if isinstance(self.status, TaskStatus) else self.status,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WorkflowNode":
        p_raw = data.get("priority", NodePriority.MEDIUM.value)
        try:
            p_enum = NodePriority(p_raw)
        except ValueError:
            p_enum = NodePriority.MEDIUM

        s_raw = data.get("status", TaskStatus.PENDING.value)
        try:
            s_enum = TaskStatus(s_raw)
        except ValueError:
            s_enum = TaskStatus.PENDING

        return cls(
            id=data.get("id", str(uuid.uuid4())),
            name=data.get("name", ""),
            agent=data.get("agent", "factory-orchestrator-agent"),
            dependencies=data.get("dependencies", []),
            capabilities=data.get("capabilities", []),
            priority=p_enum,
            estimated_duration=data.get("estimated_duration", 60.0),
            retry_policy=data.get("retry_policy", {"max_retries": 3, "backoff_factor": 1.5}),
            status=s_enum,
            metadata=data.get("metadata", {})
        )

@dataclass
class WorkflowEdge:
    source_id: str
    target_id: str
    relationship_type: str = "depends_on"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WorkflowEdge":
        return cls(
            source_id=data.get("source_id", ""),
            target_id=data.get("target_id", ""),
            relationship_type=data.get("relationship_type", "depends_on")
        )

class WorkflowGraph:
    def __init__(self, graph_id: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None):
        self.graph_id = graph_id or str(uuid.uuid4())
        self.nodes: Dict[str, WorkflowNode] = {}
        self.edges: List[WorkflowEdge] = []
        self.metadata: Dict[str, Any] = metadata or {}

    def add_node(self, node: WorkflowNode) -> None:
        self.nodes[node.id] = node

    def add_edge(self, source_id: str, target_id: str, relationship_type: str = "depends_on") -> None:
        if source_id in self.nodes and target_id in self.nodes:
            edge = WorkflowEdge(source_id=source_id, target_id=target_id, relationship_type=relationship_type)
            if edge not in self.edges:
                self.edges.append(edge)
                # Sync dependency list on node
                if source_id not in self.nodes[target_id].dependencies:
                    self.nodes[target_id].dependencies.append(source_id)

    def get_dependencies(self, node_id: str) -> List[WorkflowNode]:
        node = self.nodes.get(node_id)
        if not node:
            return []
        return [self.nodes[dep_id] for dep_id in node.dependencies if dep_id in self.nodes]

    def get_dependents(self, node_id: str) -> List[WorkflowNode]:
        dependents = []
        for n_id, n in self.nodes.items():
            if node_id in n.dependencies:
                dependents.append(n)
        return dependents

    def validate_graph(self) -> bool:
        # Validate node connections and presence
        for edge in self.edges:
            if edge.source_id not in self.nodes or edge.target_id not in self.nodes:
                return False
        return True

    def export_structure(self) -> Dict[str, Any]:
        return {
            "graph_id": self.graph_id,
            "node_count": len(self.nodes),
            "edge_count": len(self.edges),
            "nodes": {n_id: n.to_dict() for n_id, n in self.nodes.items()},
            "edges": [e.to_dict() for e in self.edges],
            "metadata": self.metadata
        }

    def to_dict(self) -> Dict[str, Any]:
        return self.export_structure()

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WorkflowGraph":
        graph = cls(graph_id=data.get("graph_id"), metadata=data.get("metadata"))
        for n_id, n_data in data.get("nodes", {}).items():
            graph.add_node(WorkflowNode.from_dict(n_data))
        for e_data in data.get("edges", []):
            graph.add_edge(e_data.get("source_id"), e_data.get("target_id"), e_data.get("relationship_type", "depends_on"))
        return graph
