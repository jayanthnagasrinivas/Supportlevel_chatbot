"""Ticket Priority and Analyzer.

Auto-suggests priority based on keywords, severity patterns, and context.
Also provides ticket status tracking and human-friendly explanations.
"""

from __future__ import annotations

import logging
from enum import Enum

logger = logging.getLogger("agent_platform.ticket_analyzer")


class Priority(str, Enum):
    """Ticket priority levels."""

    CRITICAL = "critical"  # P0: System down, data loss, security breach
    HIGH = "high"  # P1: Major functionality broken
    MEDIUM = "medium"  # P2: Feature limitation, workaround exists
    LOW = "low"  # P3: Minor issue or enhancement request


class TicketStatus(str, Enum):
    """Ticket status in lifecycle."""

    CREATED = "created"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    WAITING_CUSTOMER = "waiting_customer"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketAnalyzer:
    """Analyzes ticket data and suggests priority and next actions."""

    # Keywords that indicate severity
    SEVERITY_KEYWORDS = {
        "critical": [
            r"down",
            r"outage",
            r"breach",
            r"crash",
            r"urgent",
            r"critical",
            r"security",
            r"data loss",
        ],
        "high": [
            r"broken",
            r"error",
            r"fail",
            r"unable",
            r"cannot",
            r"issue",
            r"problem",
        ],
        "medium": [
            r"slow",
            r"timeout",
            r"delay",
            r"inconsistent",
            r"incorrect",
            r"limitation",
        ],
        "low": [
            r"enhancement",
            r"suggestion",
            r"question",
            r"documentation",
            r"typo",
        ],
    }

    STATUS_MESSAGES = {
        TicketStatus.CREATED: "Ticket created and waiting for assignment.",
        TicketStatus.ASSIGNED: "Ticket has been assigned to a team member.",
        TicketStatus.IN_PROGRESS: "Work is in progress on this ticket.",
        TicketStatus.WAITING_CUSTOMER: (
            "We're waiting for information from you. "
            "Please check the ticket for details."
        ),
        TicketStatus.RESOLVED: (
            "This ticket has been resolved. "
            "Feel free to reopen if issues continue."
        ),
        TicketStatus.CLOSED: "Ticket is closed and archived.",
    }

    STATUS_NEXT_ACTIONS = {
        TicketStatus.CREATED: [
            "Monitor for assignment (typically 1-4 hours)",
            "Provide additional details if needed",
        ],
        TicketStatus.ASSIGNED: [
            "Wait for first response from assignee",
            "Prepare any additional information",
        ],
        TicketStatus.IN_PROGRESS: [
            "Monitor progress via ticket updates",
            "Respond quickly to any requests for information",
        ],
        TicketStatus.WAITING_CUSTOMER: [
            "Check the ticket for what information is needed",
            "Reply with requested details",
        ],
        TicketStatus.RESOLVED: [
            "Test the solution in your environment",
            "Close the ticket if satisfied, or reopen if issues persist",
        ],
        TicketStatus.CLOSED: ["Contact support if issues recur"],
    }

    def suggest_priority(self, description: str, impact: str | None = None) -> Priority:
        """Suggest priority based on keywords and context.

        Args:
            description: Ticket description/summary
            impact: Impact level hint ("critical", "high", "medium", "low")

        Returns:
            Suggested Priority
        """
        text = description.lower()

        # If impact hint provided, use it as a starting point
        if impact:
            impact_priority = {
                "critical": Priority.CRITICAL,
                "high": Priority.HIGH,
                "medium": Priority.MEDIUM,
                "low": Priority.LOW,
            }
            return impact_priority.get(impact.lower(), Priority.MEDIUM)

        # Score based on keywords
        import re

        scores = {"critical": 0, "high": 0, "medium": 0, "low": 0}

        for level, keywords in self.SEVERITY_KEYWORDS.items():
            for keyword in keywords:
                if re.search(keyword, text):
                    scores[level] += 1

        # Prioritize matches: critical > high > medium > low
        if scores["critical"] > 0:
            return Priority.CRITICAL
        if scores["high"] > 0:
            return Priority.HIGH
        if scores["medium"] > 0:
            return Priority.MEDIUM

        return Priority.LOW

    def explain_status(self, status: TicketStatus) -> str:
        """Provide human-friendly explanation of status.

        Args:
            status: Ticket status

        Returns:
            Explanation string
        """
        return self.STATUS_MESSAGES.get(status, "Unknown status")

    def get_next_actions(self, status: TicketStatus) -> list[str]:
        """Suggest next actions based on current status.

        Args:
            status: Current ticket status

        Returns:
            List of suggested next actions
        """
        return self.STATUS_NEXT_ACTIONS.get(status, [])

    def generate_status_message(self, ticket_id: str, status: TicketStatus) -> str:
        """Generate a complete status message for user.

        Args:
            ticket_id: Ticket identifier
            status: Current status

        Returns:
            Formatted status message
        """
        explanation = self.explain_status(status)
        next_actions = self.get_next_actions(status)

        message = f"**Ticket #{ticket_id}**\n\n"
        message += f"Status: {status.value.upper()}\n"
        message += f"{explanation}\n\n"

        if next_actions:
            message += "Suggested next actions:\n"
            for action in next_actions:
                message += f"  • {action}\n"

        return message
