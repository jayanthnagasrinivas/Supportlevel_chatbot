"""Audit logger for decisions and actions.

This implementation appends JSON Lines to a configurable audit file. In production,
forward to secure logging or SIEM.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict

AUDIT_FILE = os.getenv("AUDIT_LOG_FILE", "audit.log")


class Auditor:
    def __init__(self, path: str | None = None):
        self.path = path or AUDIT_FILE

    def log(self, event: str, payload: Dict[str, Any]) -> None:
        entry = {
            "ts": datetime.now(timezone.utc).isoformat() + "Z",
            "event": event,
            "payload": payload,
        }
        try:
            with open(self.path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry) + "\n")
        except OSError as e:
            # Gracefully handle disk full or permission errors
            # In production, use remote logging service
            pass

    def tail(self, n: int = 20) -> list:
        try:
            with open(self.path, "r", encoding="utf-8") as fh:
                lines = fh.readlines()[-n:]
            return [json.loads(line) for line in lines if line.strip()]
        except FileNotFoundError:
            return []
