import asyncio
import datetime
import inspect
from dataclasses import dataclass, field
from typing import Dict, Any, List, Callable, Type, Set

@dataclass
class BaseEvent:
    name: str
    timestamp: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())
    payload: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ExecutionStarted(BaseEvent):
    name: str = "ExecutionStarted"

@dataclass
class ExecutionFinished(BaseEvent):
    name: str = "ExecutionFinished"

@dataclass
class TaskCreated(BaseEvent):
    name: str = "TaskCreated"

@dataclass
class TaskCompleted(BaseEvent):
    name: str = "TaskCompleted"

@dataclass
class TaskFailed(BaseEvent):
    name: str = "TaskFailed"

@dataclass
class ProjectLoaded(BaseEvent):
    name: str = "ProjectLoaded"

@dataclass
class ProviderRegistered(BaseEvent):
    name: str = "ProviderRegistered"

@dataclass
class AgentRegistered(BaseEvent):
    name: str = "AgentRegistered"

@dataclass
class WorkflowLoaded(BaseEvent):
    name: str = "WorkflowLoaded"

@dataclass
class ExecutionPlanned(BaseEvent):
    name: str = "ExecutionPlanned"

@dataclass
class DAGBuilt(BaseEvent):
    name: str = "DAGBuilt"

@dataclass
class TasksScheduled(BaseEvent):
    name: str = "TasksScheduled"

@dataclass
class QueueCreated(BaseEvent):
    name: str = "QueueCreated"

@dataclass
class PlanningCompleted(BaseEvent):
    name: str = "PlanningCompleted"

@dataclass
class ExecutionCompleted(BaseEvent):
    name: str = "ExecutionCompleted"

@dataclass
class ExecutionCancelled(BaseEvent):
    name: str = "ExecutionCancelled"

@dataclass
class TaskStarted(BaseEvent):
    name: str = "TaskStarted"

@dataclass
class TaskFinished(BaseEvent):
    name: str = "TaskFinished"

@dataclass
class TaskRetried(BaseEvent):
    name: str = "TaskRetried"

@dataclass
class WorkerStarted(BaseEvent):
    name: str = "WorkerStarted"

@dataclass
class WorkerStopped(BaseEvent):
    name: str = "WorkerStopped"

@dataclass
class WorkerFailed(BaseEvent):
    name: str = "WorkerFailed"

@dataclass
class AgentLoaded(BaseEvent):
    name: str = "AgentLoaded"

@dataclass
class AgentStarted(BaseEvent):
    name: str = "AgentStarted"

@dataclass
class AgentStopped(BaseEvent):
    name: str = "AgentStopped"

@dataclass
class AgentFailed(BaseEvent):
    name: str = "AgentFailed"

@dataclass
class AgentBusy(BaseEvent):
    name: str = "AgentBusy"

@dataclass
class AgentIdle(BaseEvent):
    name: str = "AgentIdle"

@dataclass
class AgentHeartbeat(BaseEvent):
    name: str = "AgentHeartbeat"

@dataclass
class AgentRecovered(BaseEvent):
    name: str = "AgentRecovered"

@dataclass
class ProviderConnected(BaseEvent):
    name: str = "ProviderConnected"

@dataclass
class ProviderDisconnected(BaseEvent):
    name: str = "ProviderDisconnected"

@dataclass
class ProviderFailed(BaseEvent):
    name: str = "ProviderFailed"

@dataclass
class ProviderRecovered(BaseEvent):
    name: str = "ProviderRecovered"

@dataclass
class ProviderSelected(BaseEvent):
    name: str = "ProviderSelected"

@dataclass
class ProviderFallback(BaseEvent):
    name: str = "ProviderFallback"

@dataclass
class ProviderHealthChanged(BaseEvent):
    name: str = "ProviderHealthChanged"

@dataclass
class PluginInstalled(BaseEvent):
    name: str = "PluginInstalled"

@dataclass
class PluginLoaded(BaseEvent):
    name: str = "PluginLoaded"

@dataclass
class PluginEnabled(BaseEvent):
    name: str = "PluginEnabled"

@dataclass
class PluginDisabled(BaseEvent):
    name: str = "PluginDisabled"

@dataclass
class PluginUpdated(BaseEvent):
    name: str = "PluginUpdated"

@dataclass
class PluginRemoved(BaseEvent):
    name: str = "PluginRemoved"

@dataclass
class PluginFailed(BaseEvent):
    name: str = "PluginFailed"

@dataclass
class PluginReloaded(BaseEvent):
    name: str = "PluginReloaded"

@dataclass
class KnowledgeIndexed(BaseEvent):
    name: str = "KnowledgeIndexed"

@dataclass
class KnowledgeUpdated(BaseEvent):
    name: str = "KnowledgeUpdated"

@dataclass
class KnowledgeDeleted(BaseEvent):
    name: str = "KnowledgeDeleted"

@dataclass
class KnowledgeRetrieved(BaseEvent):
    name: str = "KnowledgeRetrieved"

@dataclass
class ContextBuilt(BaseEvent):
    name: str = "ContextBuilt"

@dataclass
class SnapshotCreated(BaseEvent):
    name: str = "SnapshotCreated"

@dataclass
class SnapshotRestored(BaseEvent):
    name: str = "SnapshotRestored"

@dataclass
class IncrementalIndexCompleted(BaseEvent):
    name: str = "IncrementalIndexCompleted"

@dataclass
class GraphUpdated(BaseEvent):
    name: str = "GraphUpdated"

@dataclass
class AgentJoinedTeam(BaseEvent):
    name: str = "AgentJoinedTeam"

@dataclass
class AgentLeftTeam(BaseEvent):
    name: str = "AgentLeftTeam"

@dataclass
class MessageSent(BaseEvent):
    name: str = "MessageSent"

@dataclass
class MessageReceived(BaseEvent):
    name: str = "MessageReceived"

@dataclass
class NegotiationStarted(BaseEvent):
    name: str = "NegotiationStarted"

@dataclass
class ConsensusReached(BaseEvent):
    name: str = "ConsensusReached"

@dataclass
class ConflictDetected(BaseEvent):
    name: str = "ConflictDetected"

@dataclass
class ConflictResolved(BaseEvent):
    name: str = "ConflictResolved"

@dataclass
class ReviewCompleted(BaseEvent):
    name: str = "ReviewCompleted"

@dataclass
class TeamCompleted(BaseEvent):
    name: str = "TeamCompleted"

@dataclass
class ProjectCreated(BaseEvent):
    name: str = "ProjectCreated"

@dataclass
class RequirementsAnalyzed(BaseEvent):
    name: str = "RequirementsAnalyzed"

@dataclass
class ArchitectureGenerated(BaseEvent):
    name: str = "ArchitectureGenerated"

@dataclass
class SpecificationCompleted(BaseEvent):
    name: str = "SpecificationCompleted"

@dataclass
class PipelineCreated(BaseEvent):
    name: str = "PipelineCreated"

@dataclass
class MilestoneCompleted(BaseEvent):
    name: str = "MilestoneCompleted"

@dataclass
class ReleasePrepared(BaseEvent):
    name: str = "ReleasePrepared"

@dataclass
class SecurityScanStarted(BaseEvent):
    name: str = "SecurityScanStarted"

@dataclass
class SecurityIssueFound(BaseEvent):
    name: str = "SecurityIssueFound"

@dataclass
class PermissionDenied(BaseEvent):
    name: str = "PermissionDenied"

@dataclass
class PolicyViolation(BaseEvent):
    name: str = "PolicyViolation"

@dataclass
class ThreatDetected(BaseEvent):
    name: str = "ThreatDetected"

@dataclass
class AgentBlocked(BaseEvent):
    name: str = "AgentBlocked"

@dataclass
class AuditRecorded(BaseEvent):
    name: str = "AuditRecorded"

@dataclass
class ComplianceChecked(BaseEvent):
    name: str = "ComplianceChecked"

@dataclass
class EvolutionStarted(BaseEvent):
    name: str = "EvolutionStarted"

@dataclass
class PerformanceAnalyzed(BaseEvent):
    name: str = "PerformanceAnalyzed"

@dataclass
class FailureDetected(BaseEvent):
    name: str = "FailureDetected"

@dataclass
class OptimizationSuggested(BaseEvent):
    name: str = "OptimizationSuggested"

@dataclass
class AgentImproved(BaseEvent):
    name: str = "AgentImproved"

@dataclass
class WorkflowOptimized(BaseEvent):
    name: str = "WorkflowOptimized"

@dataclass
class PromptUpdated(BaseEvent):
    name: str = "PromptUpdated"

@dataclass
class ExperimentCompleted(BaseEvent):
    name: str = "ExperimentCompleted"

@dataclass
class EvolutionCompleted(BaseEvent):
    name: str = "EvolutionCompleted"

class EventBus:
    def __init__(self):
        self._subscribers: Dict[str, Set[Callable]] = {}

    def subscribe(self, event_name_or_type: Any, handler: Callable) -> None:
        key = self._resolve_key(event_name_or_type)
        if key not in self._subscribers:
            self._subscribers[key] = set()
        self._subscribers[key].add(handler)

    def unsubscribe(self, event_name_or_type: Any, handler: Callable) -> bool:
        key = self._resolve_key(event_name_or_type)
        if key in self._subscribers and handler in self._subscribers[key]:
            self._subscribers[key].remove(handler)
            return True
        return False

    async def publish(self, event: BaseEvent) -> None:
        key = self._resolve_key(event)
        handlers = list(self._subscribers.get(key, set()))
        wildcard_handlers = list(self._subscribers.get("*", set()))

        for handler in handlers + wildcard_handlers:
            try:
                if inspect.iscoroutinefunction(handler):
                    await handler(event)
                else:
                    handler(event)
            except Exception as e:
                print(f"[EventBus Error] Handler {handler} failed for event {key}: {str(e)}")

    def publish_sync(self, event: BaseEvent) -> None:
        """Synchronous helper for publishing events when event loop is not awaited directly."""
        key = self._resolve_key(event)
        handlers = list(self._subscribers.get(key, set()))
        wildcard_handlers = list(self._subscribers.get("*", set()))

        for handler in handlers + wildcard_handlers:
            try:
                if not inspect.iscoroutinefunction(handler):
                    handler(event)
            except Exception as e:
                print(f"[EventBus Error] Handler {handler} failed for event {key}: {str(e)}")

    async def emit(self, event_name: str, payload: Dict[str, Any]) -> None:
        event = BaseEvent(name=event_name, payload=payload)
        await self.publish(event)

    def _resolve_key(self, event_name_or_type: Any) -> str:
        if isinstance(event_name_or_type, str):
            return event_name_or_type
        if isinstance(event_name_or_type, type) and issubclass(event_name_or_type, BaseEvent):
            return event_name_or_type.__name__
        if isinstance(event_name_or_type, BaseEvent):
            if type(event_name_or_type) is BaseEvent:
                return event_name_or_type.name
            return type(event_name_or_type).__name__
        return str(event_name_or_type)
