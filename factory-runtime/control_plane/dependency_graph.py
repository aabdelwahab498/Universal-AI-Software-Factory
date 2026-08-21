from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Set

@dataclass
class ArchitectureDependencyNode:
    service_id: str
    depends_on: Set[str] = field(default_factory=set)

class DependencyGraphManager:
    """
    System-level architecture dependency graph manager mapping relationships between engines.
    """
    def __init__(self):
        self._nodes: Dict[str, ArchitectureDependencyNode] = {}
        self._build_default_runtime_graph()

    def _build_default_runtime_graph(self):
        # Default Factory architecture dependency hierarchy
        self.add_dependency("SecurityEngine", [])
        self.add_dependency("ProviderDrivers", [])
        self.add_dependency("KnowledgeEngine", [])
        self.add_dependency("PluginSDK", ["SecurityEngine"])
        self.add_dependency("AgentRuntime", ["SecurityEngine", "ProviderDrivers"])
        self.add_dependency("ExecutionEngine", ["AgentRuntime", "ProviderDrivers"])
        self.add_dependency("Orchestrator", ["ExecutionEngine", "AgentRuntime"])
        self.add_dependency("CollaborationEngine", ["AgentRuntime", "KnowledgeEngine"])
        self.add_dependency("ProjectEngine", ["Orchestrator", "CollaborationEngine", "KnowledgeEngine"])
        self.add_dependency("EvolutionEngine", ["SecurityEngine", "AgentRuntime", "KnowledgeEngine", "ExecutionEngine"])

    def add_dependency(self, service_id: str, depends_on: List[str]):
        if service_id not in self._nodes:
            self._nodes[service_id] = ArchitectureDependencyNode(service_id=service_id)
        self._nodes[service_id].depends_on.update(depends_on)

    def calculate_failure_impact(self, failed_service: str) -> List[str]:
        impacted = []
        for node_id, node in self._nodes.items():
            if failed_service in node.depends_on:
                impacted.append(node_id)
        return impacted

    def suggest_recovery_order(self) -> List[str]:
        # Topological sort for boot/recovery sequence
        visited = set()
        order = []

        def visit(node_id: str):
            if node_id not in visited:
                visited.add(node_id)
                for dep in self._nodes.get(node_id, ArchitectureDependencyNode(node_id)).depends_on:
                    if dep in self._nodes:
                        visit(dep)
                order.append(node_id)

        for n in self._nodes:
            visit(n)

        return order

    def visualize_topology(self) -> Dict[str, List[str]]:
        return {node_id: list(node.depends_on) for node_id, node in self._nodes.items()}
