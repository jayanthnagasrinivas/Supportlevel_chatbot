"""Simple JIRA adapter (mock-friendly) for creating issues and previewing payloads.

This adapter uses Basic Auth (email + API token) and the JIRA REST API. It supports
preview (dry-run) and create operations with audit logging.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Dict

import requests

logger = logging.getLogger("agent_platform.jira")


class JiraAdapter:
    def __init__(
        self,
        base_url: str | None = None,
        user: str | None = None,
        token: str | None = None,
        auditor=None,
    ):
        self.base_url = base_url or os.getenv("JIRA_BASE_URL")
        self.user = user or os.getenv("JIRA_USER")
        self.token = token or os.getenv("JIRA_API_TOKEN")
        self.auditor = auditor
        self.available = bool(self.base_url and self.user and self.token)
        logger.debug("JiraAdapter available=%s", self.available)

    def preview_issue(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if self.auditor:
            self.auditor.log("jira_preview", {"payload": payload})
        return {"preview": True, "payload": payload}

    def create_issue(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if not self.available:
            # simulate
            issue_id = f"DRY-JIRA-{payload.get('summary', '')[:10]}"
            logger.info("Jira create simulated: %s", issue_id)
            if self.auditor:
                self.auditor.log(
                    "jira_create_simulated", {"id": issue_id, "payload": payload}
                )
            return {"status": "created", "id": issue_id}
        try:
            url = f"{self.base_url}/rest/api/2/issue"
            headers = {"Content-Type": "application/json"}
            # ensure mypy knows these are strings
            assert self.user is not None and self.token is not None
            resp = requests.post(
                url,
                json=payload,
                auth=(self.user, self.token),
                headers=headers,
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            if self.auditor:
                self.auditor.log(
                    "jira_create", {"id": data.get("key"), "payload": payload}
                )
            return {"status": "created", "id": data.get("key")}
        except Exception:
            logger.exception("JIRA create failed")
            return {"status": "error"}
