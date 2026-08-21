# engineering_core/message_bus.py
"""Asynchronous message bus for internal communication.

Events are persisted in a SQLite table within the engineering database and
delivered to subscribed async handlers.
"""

import asyncio
import json
import sqlite3
from pathlib import Path
from typing import Callable, Dict, List, Optional

from .event import Event


class MessageBus:
    def __init__(self, db_path: Path | None = None):
        if db_path is None:
            # Default database location under factory-engineering/data
            data_dir = Path(__file__).resolve().parents[2] / "data"
            data_dir.mkdir(parents=True, exist_ok=True)
            db_path = data_dir / "engineering.db"
        self.db_path = db_path
        self._ensure_table()
        self._subscribers: Dict[str, List[Callable[[Event], None]]] = {}
        self._lock = asyncio.Lock()

    def _ensure_table(self) -> None:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                payload TEXT,
                timestamp TEXT NOT NULL
            )
            """
        )
        conn.commit()
        conn.close()

    async def publish(self, event: Event) -> None:
        """Persist the event and notify subscribers.

        This method is async to allow awaiting any long‑running handlers.
        """
        async with self._lock:
            # Persist event
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            payload_json = json.dumps(event.payload) if event.payload is not None else None
            c.execute(
                "INSERT INTO events (type, payload, timestamp) VALUES (?, ?, ?)",
                (event.type, payload_json, event.timestamp.isoformat()),
            )
            conn.commit()
            conn.close()

            # Dispatch to subscribers (non‑blocking)
            handlers = self._subscribers.get(event.type, [])
            for handler in handlers:
                # If handler is coroutine function, schedule it
                if asyncio.iscoroutinefunction(handler):
                    asyncio.create_task(handler(event))
                else:
                    # Run sync handlers in thread pool to avoid blocking
                    loop = asyncio.get_event_loop()
                    loop.run_in_executor(None, handler, event)

    def subscribe(self, event_type: str, handler: Callable[[Event], None]) -> None:
        """Register a handler for a specific event type.

        The handler may be a normal function or an async coroutine.
        """
        self._subscribers.setdefault(event_type, []).append(handler)

    def get_history(self, event_type: Optional[str] = None, limit: int = 100) -> List[Event]:
        """Return recent events optionally filtered by type.
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        if event_type:
            c.execute(
                "SELECT type, payload, timestamp FROM events WHERE type = ? ORDER BY id DESC LIMIT ?",
                (event_type, limit),
            )
        else:
            c.execute(
                "SELECT type, payload, timestamp FROM events ORDER BY id DESC LIMIT ?",
                (limit,),
            )
        rows = c.fetchall()
        conn.close()
        events: List[Event] = []
        for typ, payload_json, ts in rows:
            payload = json.loads(payload_json) if payload_json else None
            events.append(Event(type=typ, payload=payload, timestamp=datetime.fromisoformat(ts)))
        return events
