"""Abstract Ticketing Service: SNOW / JIRA integration (with dry-run support).

This module provides a simple interface to create tickets. In production integrate with the
real APIs and handle auth, rate limiting, retries, and error semantics.
"""

from __future__ import annotations

import logging
import os
import uuid
from typing import Any, Dict

from core.audit import Auditor

logger = logging.getLogger("agent_platform.ticketing")


class TicketingService:
    def __init__(self, dry_run: bool | None = None, auditor: Auditor | None = None):
        env = os.getenv("TICKETING_DRY_RUN")
        if dry_run is None:
            self.dry_run = str(env).lower() != "false"
        else:
            self.dry_run = dry_run
        self.auditor = auditor
        logger.debug("TicketingService dry_run=%s", self.dry_run)

    def validate_payload(self, payload: Dict[str, Any]) -> bool:
        required = ["summary", "description", "issue_type", "priority", "team"]
        for r in required:
            if r not in payload:
                logger.warning("Ticket payload missing required field: %s", r)
                return False
        return True

    def preview_ticket(
        self, payload: Dict[str, Any], system: str = "jira"
    ) -> Dict[str, Any]:
        """Return a one-click preview that the user can confirm or edit."""
        preview = {"preview": True, "system": system, "payload": payload}
        if self.auditor:
            self.auditor.log("ticket_previewed", {"system": system, "payload": payload})
        return preview

    def create_ticket(
        self, payload: Dict[str, Any], system: str = "jira"
    ) -> Dict[str, Any]:
        """Create a ticket in `system` (jira/snow). Returns a dict with ticket details.

        - Validates the payload
        - Respects `dry_run`
        """
        if not self.validate_payload(payload):
            raise ValueError("Invalid ticket payload")

        if self.dry_run:
            ticket_id = f"DRY-{uuid.uuid4().hex[:8]}"
            logger.info(
                "Dry-run: ticket not created. Simulated id=%s system=%s payload=%s",
                ticket_id,
                system,
                payload,
            )
            if self.auditor:
                self.auditor.log(
                    "ticket_created_dry",
                    {"id": ticket_id, "system": system, "payload": payload},
                )
            return {
                "status": "dry_run",
                "ticket_id": ticket_id,
                "system": system,
                "payload": payload,
            }

        # In a production implementation, add API calls to JIRA or ServiceNow here.
        # We simulate success for now.
        ticket_id = f"{system.upper()}-{uuid.uuid4().hex[:8]}"
        logger.info("Created ticket id=%s system=%s", ticket_id, system)
        if self.auditor:
            self.auditor.log(
                "ticket_created",
                {"id": ticket_id, "system": system, "payload": payload},
            )
        return {
            "status": "created",
            "ticket_id": ticket_id,
            "system": system,
            "payload": payload,
        }
