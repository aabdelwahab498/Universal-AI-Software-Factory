"""
Terminal Manager (v0.14.0)
Virtual workspace terminal session manager handling tab instances, command execution history,
environment variables, and stream buffers.
"""

import time
import uuid
from typing import Dict, Any, List, Optional


class TerminalSession:
    """Represents a virtual terminal tab session."""

    def __init__(self, session_id: str, name: str = "Terminal"):
        self.session_id: str = session_id
        self.name: str = name
        self.created_at: float = time.time()
        self.env: Dict[str, str] = {"PATH": "/usr/local/bin:/usr/bin", "SHELL": "/bin/bash"}
        self.history: List[str] = []
        self.output_buffer: List[str] = [f"Factory Terminal [{name}] initialized."]

    def execute(self, command: str) -> Dict[str, Any]:
        """Simulates execution of a terminal command."""
        self.history.append(command)
        self.output_buffer.append(f"$ {command}")
        
        # Virtual command evaluation
        output = f"Executed: {command}"
        if command.startswith("echo"):
            output = command[5:].strip()
        elif command == "pwd":
            output = "/workspace"
        elif command == "whoami":
            output = "factory-developer"
        elif command == "env":
            output = "\n".join(f"{k}={v}" for k, v in self.env.items())

        self.output_buffer.append(output)
        return {
            "session_id": self.session_id,
            "command": command,
            "output": output,
            "status": "COMPLETED",
            "exit_code": 0
        }


class TerminalManager:
    """
    Manages multiple virtual terminal sessions within the workspace.
    """

    def __init__(self):
        self.sessions: Dict[str, TerminalSession] = {}
        self.active_session_id: Optional[str] = None
        # Create default main terminal session
        self.create_session("Main Terminal")

    def create_session(self, name: str = "Terminal") -> str:
        """Creates a new terminal session tab."""
        session_id = str(uuid.uuid4())
        session = TerminalSession(session_id=session_id, name=name)
        self.sessions[session_id] = session
        self.active_session_id = session_id
        return session_id

    def execute_command(self, session_id: str, command: str) -> Dict[str, Any]:
        """Executes a command inside the specified terminal session."""
        if session_id not in self.sessions:
            raise KeyError(f"Terminal session '{session_id}' not found.")
        return self.sessions[session_id].execute(command)

    def get_output(self, session_id: str) -> List[str]:
        """Gets output buffer history for a session."""
        if session_id not in self.sessions:
            return []
        return self.sessions[session_id].output_buffer

    def close_session(self, session_id: str) -> bool:
        """Closes a terminal session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            if self.active_session_id == session_id:
                self.active_session_id = list(self.sessions.keys())[0] if self.sessions else None
            return True
        return False

    def list_sessions(self) -> List[Dict[str, Any]]:
        """Lists active terminal session tabs."""
        return [
            {
                "session_id": s.session_id,
                "name": s.name,
                "created_at": s.created_at,
                "history_length": len(s.history),
                "is_active": s.session_id == self.active_session_id
            }
            for s in self.sessions.values()
        ]
