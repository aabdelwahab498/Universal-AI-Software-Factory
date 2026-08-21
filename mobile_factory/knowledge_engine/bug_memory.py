"""
Bug Memory (v1.0.0)
Indexes historical bugs, root causes, proven repairs, affected modules, and repair success rates.
"""

from __future__ import annotations
from typing import Dict, Any, List, Optional
from mobile_factory.knowledge_engine.models import BugKnowledge


class BugMemory:
    """
    Stores historical bugs and repair actions to accelerate self-healing and code verification.
    """

    def __init__(self) -> None:
        self.bugs: Dict[str, BugKnowledge] = {}
        self._seed_bugs()

    def _seed_bugs(self) -> None:
        defaults = [
            BugKnowledge("bug_conn_leak", "Database Connection Leak", "Unclosed cursor in async session", "Use async context manager session.begin()", "Database Layer", 0.98, 3),
            BugKnowledge("bug_cache_stampede", "Cache Stampede", "High concurrency miss on key expiry", "Implement mutex lock on cache re-warm", "Cache Service", 0.95, 2),
            BugKnowledge("bug_jwt_expiry", "JWT Token Validation Error", "Clock skew between auth & API gateway", "Add 60s leeway to JWT verification", "Auth Gateway", 0.99, 5)
        ]
        for b in defaults:
            self.store_bug(b)

    def store_bug(self, bug: BugKnowledge) -> None:
        self.bugs[bug.bug_id] = bug

    def find_repairs_for_bug_type(self, bug_type: str) -> List[BugKnowledge]:
        return [b for b in self.bugs.values() if bug_type.lower() in b.bug_type.lower()]

    def list_most_common_bugs(self) -> List[BugKnowledge]:
        return sorted(self.bugs.values(), key=lambda b: b.recurrence_count, reverse=True)
