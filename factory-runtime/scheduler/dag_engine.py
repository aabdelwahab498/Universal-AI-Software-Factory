from typing import List, Dict, Set, Any
from models.workflow_graph import WorkflowGraph, WorkflowNode

class CycleDetectedError(Exception):
    """Raised when a circular dependency is detected in the Workflow Graph."""
    pass

class DAGEngine:
    def __init__(self, graph: WorkflowGraph):
        self.graph = graph

    def detect_cycles(self) -> List[str]:
        """
        Detect cycles using DFS coloring (WHITE=0, GRAY=1, BLACK=2).
        Returns a list of node IDs involved in a cycle if found, or empty list.
        """
        color: Dict[str, int] = {node_id: 0 for node_id in self.graph.nodes}
        cycle_path: List[str] = []

        def dfs(node_id: str, path: List[str]) -> bool:
            color[node_id] = 1  # GRAY (visiting)
            path.append(node_id)

            node = self.graph.nodes[node_id]
            for dep_id in node.dependencies:
                if dep_id in color:
                    if color[dep_id] == 1:  # Cycle found
                        cycle_start_idx = path.index(dep_id)
                        cycle_path.extend(path[cycle_start_idx:])
                        cycle_path.append(dep_id)
                        return True
                    elif color[dep_id] == 0:
                        if dfs(dep_id, path):
                            return True

            color[node_id] = 2  # BLACK (visited)
            path.pop()
            return False

        for node_id in self.graph.nodes:
            if color[node_id] == 0:
                if dfs(node_id, []):
                    return cycle_path

        return []

    def get_topological_sort(self) -> List[WorkflowNode]:
        """
        Performs Kahn's algorithm for topological sorting.
        Raises CycleDetectedError if a graph cycle exists.
        """
        cycle = self.detect_cycles()
        if cycle:
            raise CycleDetectedError(f"Circular dependency detected in graph: {' -> '.join(cycle)}")

        in_degree: Dict[str, int] = {node_id: 0 for node_id in self.graph.nodes}
        # In-degree counts incoming edges (number of tasks depending on prerequisites)
        # Note: node.dependencies lists prerequisite tasks that must complete BEFORE node
        adj: Dict[str, List[str]] = {node_id: [] for node_id in self.graph.nodes}

        for node_id, node in self.graph.nodes.items():
            for dep_id in node.dependencies:
                if dep_id in adj:
                    adj[dep_id].append(node_id)
                    in_degree[node_id] += 1

        # Queue nodes with in-degree 0 (no prerequisites)
        queue = [node_id for node_id, deg in in_degree.items() if deg == 0]
        sorted_nodes: List[WorkflowNode] = []

        while queue:
            curr_id = queue.pop(0)
            sorted_nodes.append(self.graph.nodes[curr_id])

            for neighbor in adj.get(curr_id, []):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)

        if len(sorted_nodes) != len(self.graph.nodes):
            raise CycleDetectedError("Unresolved dependency cycle detected in Workflow Graph.")

        return sorted_nodes

    def get_parallel_execution_layers(self) -> List[List[WorkflowNode]]:
        """
        Groups nodes into parallel execution layers (stages).
        Stage 0 nodes have 0 dependencies and run in parallel.
        Stage N nodes depend only on Stage < N nodes.
        """
        cycle = self.detect_cycles()
        if cycle:
            raise CycleDetectedError(f"Circular dependency detected: {' -> '.join(cycle)}")

        node_stage: Dict[str, int] = {}
        in_degree: Dict[str, int] = {node_id: 0 for node_id in self.graph.nodes}
        adj: Dict[str, List[str]] = {node_id: [] for node_id in self.graph.nodes}

        for node_id, node in self.graph.nodes.items():
            for dep_id in node.dependencies:
                if dep_id in adj:
                    adj[dep_id].append(node_id)
                    in_degree[node_id] += 1

        current_stage = [node_id for node_id, deg in in_degree.items() if deg == 0]
        stage_num = 0
        layers: List[List[WorkflowNode]] = []

        while current_stage:
            stage_nodes = [self.graph.nodes[nid] for nid in current_stage]
            layers.append(stage_nodes)

            next_stage = []
            for nid in current_stage:
                for neighbor in adj.get(nid, []):
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        next_stage.append(neighbor)

            current_stage = next_stage
            stage_num += 1

        return layers

    def export_graph_summary(self) -> Dict[str, Any]:
        layers = self.get_parallel_execution_layers()
        return {
            "total_nodes": len(self.graph.nodes),
            "total_edges": len(self.graph.edges),
            "execution_stages": len(layers),
            "layers": [
                [{"id": n.id, "name": n.name, "agent": n.agent} for n in layer]
                for layer in layers
            ]
        }
