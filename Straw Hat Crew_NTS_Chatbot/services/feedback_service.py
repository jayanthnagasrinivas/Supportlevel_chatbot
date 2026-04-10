"""Stores feedback and pattern counts for auto-resolution suggestions and flows."""

from __future__ import annotations

import threading
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class FeedbackEntry:
    session_id: str
    topic: str
    helpful: bool
    note: str | None = None


class FeedbackService:
    def __init__(self):
        self._lock = threading.RLock()
        self._feedback: List[FeedbackEntry] = []
        self._patterns: Dict[str, int] = {}

    def record_feedback(
        self, session_id: str, topic: str, helpful: bool, note: str | None = None
    ):
        with self._lock:
            self._feedback.append(
                FeedbackEntry(
                    session_id=session_id, topic=topic, helpful=helpful, note=note
                )
            )
            if not helpful:
                self._patterns[topic] = self._patterns.get(topic, 0) + 1

    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            total = len(self._feedback)
            helpful = sum(1 for f in self._feedback if f.helpful)
            return {
                "total": total,
                "helpful": helpful,
                "not_helpful": total - helpful,
                "patterns": dict(self._patterns),
            }
