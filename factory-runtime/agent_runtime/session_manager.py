import uuid
import datetime
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, List, Optional

@dataclass
class AgentSession:
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    agent_id: str = ""
    started_at: str = field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())
    finished_at: Optional[str] = None
    duration: float = 0.0
    tasks_executed: int = 0
    failures: int = 0
    retries: int = 0
    artifacts: List[str] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)
    resume_state: Dict[str, Any] = field(default_factory=dict)

    def complete(self) -> None:
        self.finished_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        try:
            start_dt = datetime.datetime.fromisoformat(self.started_at)
            end_dt = datetime.datetime.fromisoformat(self.finished_at)
            self.duration = (end_dt - start_dt).total_seconds()
        except Exception:
            self.duration = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentSession":
        return cls(
            session_id=data.get("session_id", str(uuid.uuid4())),
            agent_id=data.get("agent_id", ""),
            started_at=data.get("started_at", datetime.datetime.now(datetime.timezone.utc).isoformat()),
            finished_at=data.get("finished_at"),
            duration=data.get("duration", 0.0),
            tasks_executed=data.get("tasks_executed", 0),
            failures=data.get("failures", 0),
            retries=data.get("retries", 0),
            artifacts=data.get("artifacts", []),
            logs=data.get("logs", []),
            resume_state=data.get("resume_state", {})
        )


class SessionManager:
    def __init__(self):
        self._active_sessions: Dict[str, AgentSession] = {}
        self._history: List[AgentSession] = []

    def start_session(self, agent_id: str) -> AgentSession:
        session = AgentSession(agent_id=agent_id)
        self._active_sessions[agent_id] = session
        return session

    def get_active_session(self, agent_id: str) -> Optional[AgentSession]:
        return self._active_sessions.get(agent_id)

    def record_task_completion(self, agent_id: str, artifacts: Optional[List[str]] = None) -> None:
        sess = self.get_active_session(agent_id)
        if sess:
            sess.tasks_executed += 1
            if artifacts:
                sess.artifacts.extend(artifacts)

    def record_task_failure(self, agent_id: str, error_msg: str) -> None:
        sess = self.get_active_session(agent_id)
        if sess:
            sess.failures += 1
            sess.logs.append(f"[FAIL] {error_msg}")

    def end_session(self, agent_id: str) -> Optional[AgentSession]:
        sess = self._active_sessions.pop(agent_id, None)
        if sess:
            sess.complete()
            self._history.append(sess)
        return sess

    def restore_session(self, session_data: Dict[str, Any]) -> AgentSession:
        sess = AgentSession.from_dict(session_data)
        self._active_sessions[sess.agent_id] = sess
        return sess
