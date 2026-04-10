"""Simple ServiceNow adapter (mock-friendly) for creating incidents.

This adapter uses basic auth with API token and the ServiceNow table API. Mocked if not available.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Dict

import requests

logger = logging.getLogger("agent_platform.snow")


class SnowAdapter:
    def __init__(
        self,
        base_url: str | None = None,
        user: str | None = None,
        token: str | None = None,
        auditor=None,
    ):
        self.base_url = base_url or os.getenv("SNOW_BASE_URL")
        self.user = user or os.getenv("SNOW_USER")
        self.token = token or os.getenv("SNOW_API_TOKEN")
        self.auditor = auditor
        self.available = bool(self.base_url and self.user and self.token)
        logger.debug("SnowAdapter available=%s", self.available)

    def preview_incident(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if self.auditor:
            self.auditor.log("snow_preview", {"payload": payload})
        return {"preview": True, "payload": payload}

    def create_incident(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if not self.available:
            incident_id = f"DRY-SNOW-{payload.get('summary', '')[:10]}"
            logger.info("SNOW create simulated: %s", incident_id)
            if self.auditor:
                self.auditor.log(
                    "snow_create_simulated", {"id": incident_id, "payload": payload}
                )
            return {"status": "created", "id": incident_id}
        try:
            url = f"{self.base_url}/api/now/table/incident"
            headers = {"Content-Type": "application/json"}
            # `self.user` and `self.token` are guaranteed when `self.available` is True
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
                    "snow_create",
                    {"id": data.get("result", {}).get("sys_id"), "payload": payload},
                )
            return {"status": "created", "id": data.get("result", {}).get("sys_id")}
        except Exception:
            logger.exception("ServiceNow create failed")
            return {"status": "error"}
