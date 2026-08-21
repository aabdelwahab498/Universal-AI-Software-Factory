"""
Session Manager (v0.17.0)
User session tokens, expiry tracking, active session management, and invalidation.
"""

import time
import uuid
from typing import Dict, Any, Optional


class SessionManager:
    """
    Manages active user web and API sessions.
    """

    def __init__(self, session_ttl_sec: float = 86400.0):
        self.session_ttl_sec: float = session_ttl_sec
        self.active_sessions: Dict[str, Dict[str, Any]] = {}

    def create_session(self, user_email: str, tenant_id: str) -> str:
        """Creates a session token for an authenticated user."""
        session_token = f"SESS-{uuid.uuid4().hex}"
        self.active_sessions[session_token] = {
            "token": session_token,
            "email": user_email,
            "tenant_id": tenant_id,
            "created_at": time.time(),
            "expires_at": time.time() + self.session_ttl_sec
        }
        return session_token

    def validate_session(self, session_token: str) -> Optional[Dict[str, Any]]:
        """Validates if session token is active and unexpired."""
        sess = self.active_sessions.get(session_token)
        if sess and time.time() < sess["expires_at"]:
            return sess
        return None

    def invalidate_session(self, session_token: str) -> bool:
        """Invalidates an active session."""
        if session_token in self.active_sessions:
            del self.active_sessions[session_token]
            return True
        return False
