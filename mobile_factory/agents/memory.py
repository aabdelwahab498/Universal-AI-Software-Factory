"""
Agent Memory Infrastructure (v1.0.0)
Provides thread-safe in-memory and local file persistence abstractions for agent reasoning, decisions, and turn-by-turn conversations.
"""

from __future__ import annotations
import json
import threading
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional
from mobile_factory.agents.decision import Decision, DecisionResult
from mobile_factory.agents.protocol import AgentMessage


class ConversationMemory:
    """Stores turn-by-turn messages and prompt exchanges."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.messages: List[AgentMessage] = []

    def add_message(self, message: AgentMessage) -> None:
        """Appends a message to conversation memory."""
        with self._lock:
            self.messages.append(message)

    def get_history(self) -> List[Dict[str, Any]]:
        """Returns message history list."""
        with self._lock:
            return [m.to_dict() for m in self.messages]

    def clear(self) -> None:
        """Clears conversation memory."""
        with self._lock:
            self.messages.clear()


class DecisionMemory:
    """Stores historical agent decisions and evaluation outcomes."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.decisions: List[DecisionResult] = []

    def add_decision(self, result: DecisionResult) -> None:
        """Appends a decision result to memory."""
        with self._lock:
            self.decisions.append(result)

    def get_decisions(self) -> List[Dict[str, Any]]:
        """Returns list of decisions."""
        with self._lock:
            return [d.to_dict() for d in self.decisions]

    def clear(self) -> None:
        """Clears decision memory."""
        with self._lock:
            self.decisions.clear()


class ExecutionMemory:
    """Stores task execution histories and diagnostic logs."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.records: List[Dict[str, Any]] = []

    def record_execution(self, task_id: str, action: str, result_summary: Dict[str, Any]) -> None:
        """Records a task execution log."""
        with self._lock:
            self.records.append({
                "task_id": task_id,
                "action": action,
                "result": result_summary
            })

    def get_records(self) -> List[Dict[str, Any]]:
        """Returns execution history records."""
        with self._lock:
            return list(self.records)

    def clear(self) -> None:
        """Clears execution memory."""
        with self._lock:
            self.records.clear()


class AgentMemory:
    """Consolidated Agent Memory store managing conversation, decisions, and execution logs with local JSON persistence."""

    def __init__(self) -> None:
        self.conversation = ConversationMemory()
        self.decisions = DecisionMemory()
        self.execution = ExecutionMemory()

    def save_to_file(self, file_path: Path) -> None:
        """Persists agent memory state to a local JSON file."""
        data = {
            "conversation": self.conversation.get_history(),
            "decisions": self.decisions.get_decisions(),
            "execution": self.execution.get_records()
        }
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def clear(self) -> None:
        """Clears all memory stores."""
        self.conversation.clear()
        self.decisions.clear()
        self.execution.clear()
