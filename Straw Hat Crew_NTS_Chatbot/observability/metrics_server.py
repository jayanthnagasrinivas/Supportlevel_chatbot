"""Prometheus metrics server integration (expose counters defined in Telemetry).

Uses prometheus_client to expose a pull endpoint. Telemetry events in the app should
increment the corresponding Prometheus counters.
"""

from __future__ import annotations

import logging
import os

from prometheus_client import Counter, start_http_server

logger = logging.getLogger("agent_platform.metrics")

# Define counters to mirror Telemetry keys
SUPPORT_AUTO_SUGGESTS = Counter(
    "support_auto_suggests", "Number of auto-suggests issued by the support agent"
)
TRIAGE_RUNS = Counter("triage_runs", "Number of triage runs")
TICKETS_CREATED = Counter(
    "tickets_created", "Number of tickets created (including dry-run)"
)
CLARIFY_QUESTIONS = Counter("clarify_questions", "Number of clarifying questions asked")


def start_metrics_server(port: int | None = None):
    # Determine port safely: prefer explicit arg, then env var, then default
    if port is not None:
        p = int(port)
    else:
        env = os.getenv("METRICS_PORT")
        if env:
            p = int(env)
        else:
            p = 8000
    start_http_server(p)
    logger.info("Prometheus metrics server started on port %d", p)
