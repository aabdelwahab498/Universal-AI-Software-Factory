# engineering_core/event.py
"""Event model for the Engineering Message Bus.

Each event carries a type identifier, an optional payload dictionary, and a timestamp.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class Event:
    type: str
    payload: Optional[Dict[str, Any]] = None
    timestamp: datetime = datetime.utcnow()
