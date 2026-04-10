"""Automated Issue Triage Agent.

Uses heuristic rules to classify issues, assign priority and recommend owner team. Produces a structured ticket payload.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

logger = logging.getLogger("agent_platform.triage")


class TriageAgent:
    def __init__(self):
        # simple mapping of keywords to teams
        self.team_map = {
            "auth": "Identity Team",
            "access": "Identity Team",
            "performance": "Platform Team",
            "latency": "Platform Team",
            "feature": "Product Team",
            "bug": "Engineering Team",
            "security": "Security Team",
        }
        # mock auto-resolution stats
        self._resolution_stats = {
            "reset_access": {"success_rate": 0.7, "cost": "low"},
            "restart_service": {"success_rate": 0.6, "cost": "medium"},
        }
        # SLA mapping
        self._sla_by_priority = {"P1": 30, "P2": 240, "P3": 1440, "P4": 4320}

    def analyze_issue(self, text: str) -> Dict[str, Any]:
        t = text.lower()
        issue_type = "Bug"
        if any(w in t for w in ["access", "permission", "forbidden"]):
            issue_type = "Access"
        elif any(w in t for w in ["slow", "latency", "delay", "performance"]):
            issue_type = "Performance"
        elif any(w in t for w in ["feature", "enhance", "request"]):
            issue_type = "Feature Request"

        # priority heuristics
        priority = "P3"
        if any(
            w in t
            for w in ["data loss", "down", "can't login", "security", "compromise"]
        ):
            priority = "P1"
        elif any(w in t for w in ["unable", "cannot", "issue", "error"]):
            priority = "P2"

        # assign team by scanning keywords
        recommended_team = "Engineering Team"
        for k, v in self.team_map.items():
            if k in t:
                recommended_team = v
                break

        # confidence (heuristic)
        confidence = 0.6
        if issue_type != "Bug":
            confidence = 0.75
        if priority == "P1":
            confidence = 0.9

        ticket_payload = {
            "summary": (t[:120]).capitalize(),
            "description": text,
            "issue_type": issue_type,
            "priority": priority,
            "team": recommended_team,
        }

        # decide ticketing system
        ticket_system = "snow" if issue_type == "Access" else "jira"

        result = {
            "issue_type": issue_type,
            "priority": priority,
            "team": recommended_team,
            "confidence": confidence,
            "ticket_payload": ticket_payload,
            "ticket_system": ticket_system,
        }
        logger.info("Triage result: %s", result)
        return result

    def get_sla(self, priority: str) -> int:
        return self._sla_by_priority.get(priority, 1440)

    def auto_resolution_suggestions(self, text: str) -> Dict[str, Any]:
        """Return mock auto-resolution suggestions and historical success data."""
        t = text.lower()
        if "access" in t or "permission" in t:
            s = self._resolution_stats["reset_access"]
            return {
                "suggestion": "Try resetting user access or reassigning permissions.",
                "success_rate": s["success_rate"],
                "explain": "Resetting access solves ~70% of access-related issues.",
            }
        if "down" in t or "service" in t:
            s = self._resolution_stats["restart_service"]
            return {
                "suggestion": "Try restarting the affected service or checking recent deploys.",
                "success_rate": s["success_rate"],
                "explain": "Restart/rollback resolves ~60% of service outages.",
            }
        return {
            "suggestion": "No automated suggestion available.",
            "success_rate": 0.0,
            "explain": "",
        }

    def evaluate_solution(self, suggestion: str) -> Dict[str, Any]:
        """Assess risk of a suggested action (mock heuristics)."""
        s = suggestion.lower()
        risk = 0.1
        if any(w in s for w in ["delete", "drop", "remove", "reset access"]):
            risk = 0.6
        if any(w in s for w in ["restart", "rollback"]):
            risk = 0.4
        return {"risk_score": risk, "explanation": "heuristic risk evaluation"}
