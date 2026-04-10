"""Redis-backed Memory implementation (pluggable with in-memory Memory)."""

from __future__ import annotations

import json
import logging
import os
from typing import Any, List

from core.memory import SessionState, Turn

# redis module may be unavailable in some environments; annotate as Any for mypy
redis: Any = None
try:
    import redis  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    redis = None

logger = logging.getLogger("agent_platform.memory_redis")


class RedisMemory:
    def __init__(self, url: str | None = None):
        self.url = url or os.getenv("REDIS_URL")
        self.available = bool(self.url and redis)
        if self.available:
            self.client = redis.from_url(self.url, decode_responses=True)
        # lock settings for distributed safety (uses redis-py Lock)
        self._lock_timeout = int(os.getenv("REDIS_LOCK_TIMEOUT", 10))  # seconds
        self._lock_retry = float(os.getenv("REDIS_LOCK_RETRY", 0.1))
        logger.debug(
            "RedisMemory available=%s url=%s lock_timeout=%s",
            self.available,
            self.url,
            self._lock_timeout,
        )

    def _key(self, session_id: str) -> str:
        return f"session:{session_id}"

    def _lock_name(self, session_id: str) -> str:
        return f"session:{session_id}:lock"

    def _with_lock(self, session_id: str):
        """Context manager for redis lock on a session."""
        if not self.available:
            # noop context manager
            class _Noop:
                def __enter__(self):
                    return None

                def __exit__(self, exc_type, exc, tb):
                    return False

            return _Noop()

        return self.client.lock(
            self._lock_name(session_id),
            timeout=self._lock_timeout,
            sleep=self._lock_retry,
        )

    def create_session(self, session_id: str) -> SessionState:
        # ensure key exists
        if not self.available:
            raise RuntimeError("Redis not configured")
        with self._with_lock(session_id):
            if not self.client.exists(self._key(session_id)):
                state: dict[str, Any] = {"turns": [], "metadata": {}}
                self.client.set(self._key(session_id), json.dumps(state))
                return SessionState(session_id=session_id)
            # return lightweight SessionState from stored data
            raw = json.loads(self.client.get(self._key(session_id)))
            turns = [Turn(**t) for t in raw.get("turns", [])]
            return SessionState(
                session_id=session_id, turns=turns, metadata=raw.get("metadata", {})
            )

    def append(
        self, session_id: str, role: str, text: str, meta: dict | None = None
    ) -> None:
        if not self.available:
            raise RuntimeError("Redis not configured")
        # acquire lock to ensure append is atomic across processes
        with self._with_lock(session_id):
            raw = self.client.get(self._key(session_id))
            state: dict[str, Any]
            if raw:
                state = json.loads(raw)
            else:
                state = {"turns": [], "metadata": {}}
            state["turns"].append({"role": role, "text": text, "meta": meta or {}})
            # trim to a reasonable cap to avoid unbounded growth in demo
            max_turns = int(os.getenv("REDIS_MAX_TURNS", 1000))
            if len(state["turns"]) > max_turns:
                state["turns"] = state["turns"][-max_turns:]
            self.client.set(self._key(session_id), json.dumps(state))

    def get_context(self, session_id: str, limit: int | None = 10) -> List[Turn]:
        if not self.available:
            raise RuntimeError("Redis not configured")
        # read under lock to avoid torn reads while another process writes
        with self._with_lock(session_id):
            raw = self.client.get(self._key(session_id))
            if not raw:
                return []
            state: dict[str, Any] = json.loads(raw)
            turns = [Turn(**t) for t in state.get("turns", [])]
            return turns[-limit:] if limit else turns

    def clear_session(self, session_id: str) -> None:
        if not self.available:
            raise RuntimeError("Redis not configured")
        self.client.delete(self._key(session_id))
