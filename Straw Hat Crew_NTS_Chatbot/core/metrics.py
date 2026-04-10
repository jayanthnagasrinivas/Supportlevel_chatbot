"""Simple telemetry/metrics collector for the demo platform.

This can be replaced by pushing to Prometheus / Application Insights in production.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict


class Telemetry:
    def __init__(self):
        self.counters: Counter = Counter()
        self.timers: Dict[str, list] = {}

    def incr(self, key: str, n: int = 1):
        self.counters[key] += n

    def record_time(self, key: str, seconds: float):
        self.timers.setdefault(key, []).append(seconds)

    def snapshot(self) -> Dict[str, Any]:
        return {
            "counters": dict(self.counters),
            "timers": {k: len(v) for k, v in self.timers.items()},
        }

    def print_summary(self):
        snap = self.snapshot()
        print("Telemetry snapshot:")
        for k, v in snap["counters"].items():
            print(f" - {k}: {v}")
        for k, v in snap["timers"].items():
            print(f" - {k}: {v} records")
