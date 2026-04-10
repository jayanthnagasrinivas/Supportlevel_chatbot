"""Simple in-memory session memory store.

This is a lightweight, thread-safe memory implementation intended for demo and testing. Replace
with Redis or another persistent store for production.
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, field
from typing import Any, Dict, List

logger = logging.getLogger("agent_platform.memory")


@dataclass
class Turn:
    role: str  # 'user' or 'agent'
    text: str
    meta: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SessionState:
    session_id: str
    turns: List[Turn] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class Memory:
    """Thread-safe in-memory session store.

    Methods:
        create_session(session_id)
        append(session_id, role, text, meta=None)
        get_context(session_id, limit=None)
        clear_session(session_id)
    """

    def __init__(self):
        self._sessions: Dict[str, SessionState] = {}
        self._lock = threading.RLock()

    def create_session(self, session_id: str) -> SessionState:
        with self._lock:
            if session_id not in self._sessions:
                self._sessions[session_id] = SessionState(session_id=session_id)
                logger.debug("Created new session %s", session_id)
            return self._sessions[session_id]

    def append(
        self, session_id: str, role: str, text: str, meta: Dict[str, Any] | None = None
    ) -> None:
        state = self.create_session(session_id)
        turn = Turn(role=role, text=text, meta=meta or {})
        with self._lock:
            state.turns.append(turn)
            logger.debug("Appended turn to %s: %s", session_id, turn)

    def get_context(self, session_id: str, limit: int | None = 10) -> List[Turn]:
        state = self.create_session(session_id)
        with self._lock:
            return state.turns[-limit:] if limit else list(state.turns)

    def clear_session(self, session_id: str) -> None:
        with self._lock:
            if session_id in self._sessions:
                del self._sessions[session_id]
                logger.debug("Cleared session %s", session_id)
