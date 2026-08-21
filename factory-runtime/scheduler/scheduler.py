from enum import Enum
from typing import Dict, Any, List, Optional
from models.workflow_graph import WorkflowGraph, WorkflowNode
from queue.execution_queue import ExecutionQueue, QueueItem
from .dag_engine import DAGEngine
from .priority_queue import PriorityTaskQueue

class SchedulingPolicy(str, Enum):
    FIFO = "FIFO"
    PRIORITY = "PRIORITY"
    DEPENDENCY = "DEPENDENCY"

class RuntimeScheduler:
    def __init__(self, policy: SchedulingPolicy = SchedulingPolicy.DEPENDENCY):
        self.policy = policy

    def schedule(self, graph: WorkflowGraph) -> ExecutionQueue:
        dag_engine = DAGEngine(graph)
        layers = dag_engine.get_parallel_execution_layers()

        queue = ExecutionQueue(queue_id=f"queue_{graph.graph_id}")

        for stage_index, layer in enumerate(layers):
            if self.policy == SchedulingPolicy.PRIORITY:
                pq = PriorityTaskQueue()
                for node in layer:
                    pq.push(node)
                while not pq.is_empty():
                    node = pq.pop()
                    if node:
                        queue.enqueue(QueueItem.from_node(node, execution_stage=stage_index))
            elif self.policy == SchedulingPolicy.FIFO:
                for node in layer:
                    queue.enqueue(QueueItem.from_node(node, execution_stage=stage_index))
            else:  # DEPENDENCY (Default: stage-grouped + priority sorted)
                # Sort stage nodes by priority descending
                sorted_layer = sorted(
                    layer,
                    key=lambda n: n.priority.value if hasattr(n.priority, 'value') else int(n.priority),
                    reverse=True
                )
                for node in sorted_layer:
                    queue.enqueue(QueueItem.from_node(node, execution_stage=stage_index))

        return queue

    def get_schedule_summary(self, graph: WorkflowGraph) -> Dict[str, Any]:
        queue = self.schedule(graph)
        dag_engine = DAGEngine(graph)
        summary = dag_engine.export_graph_summary()
        summary["policy"] = self.policy.value
        summary["total_queued_items"] = queue.size()
        return summary
