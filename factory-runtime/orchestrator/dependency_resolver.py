from typing import Dict, Any, List, Set, Optional
from models.workflow_graph import WorkflowNode, WorkflowGraph, NodePriority
from models.execution import Task

class DependencyResolver:
    def __init__(self):
        pass

    def resolve_task_dependencies(self, tasks: List[Task]) -> WorkflowGraph:
        """
        Converts a list of tasks into a dependency-resolved WorkflowGraph.
        Resolves implicit pipeline stage dependencies if explicit dependencies are omitted.
        """
        graph = WorkflowGraph()
        nodes: List[WorkflowNode] = []

        for i, t in enumerate(tasks):
            # Resolve capabilities based on assigned agent
            capabilities = self._infer_capabilities(t.agent, t.name)
            priority = self._infer_priority(t.name, t.agent)
            
            node = WorkflowNode(
                id=t.id if t.id else f"node_{i+1}",
                name=t.name or f"task_{i+1}",
                agent=t.agent or "factory-orchestrator-agent",
                dependencies=list(t.dependencies),
                capabilities=capabilities,
                priority=priority,
                estimated_duration=60.0,
                status=t.status,
                metadata=t.payload
            )
            nodes.append(node)
            graph.add_node(node)

        # If no explicit dependencies exist in task list, resolve sequential chain dependencies
        has_explicit = any(len(n.dependencies) > 0 for n in nodes)
        if not has_explicit and len(nodes) > 1:
            for i in range(1, len(nodes)):
                source_node = nodes[i-1]
                target_node = nodes[i]
                graph.add_edge(source_node.id, target_node.id)

        # If explicit dependencies exist, populate edges
        if has_explicit:
            for node in nodes:
                for dep_id in node.dependencies:
                    if dep_id in graph.nodes:
                        graph.add_edge(dep_id, node.id)

        return graph

    def _infer_capabilities(self, agent: str, task_name: str) -> List[str]:
        caps = [agent]
        name_lower = task_name.lower()
        if "arch" in name_lower or "design" in name_lower:
            caps.append("architecture_design")
        if "db" in name_lower or "sql" in name_lower:
            caps.append("database_migrations")
        if "backend" in name_lower or "api" in name_lower:
            caps.append("backend_development")
        if "frontend" in name_lower or "ui" in name_lower:
            caps.append("frontend_development")
        if "security" in name_lower or "auth" in name_lower:
            caps.append("security_audit")
        if "qa" in name_lower or "test" in name_lower:
            caps.append("quality_assurance")
        return caps

    def _infer_priority(self, task_name: str, agent: str) -> NodePriority:
        name_lower = task_name.lower()
        if "sec" in name_lower or "auth" in name_lower or agent == "security-agent":
            return NodePriority.CRITICAL
        elif "arch" in name_lower or "db" in name_lower or agent in ["architect-agent", "database-agent"]:
            return NodePriority.HIGH
        elif "qa" in name_lower or "release" in name_lower:
            return NodePriority.HIGH
        return NodePriority.MEDIUM
