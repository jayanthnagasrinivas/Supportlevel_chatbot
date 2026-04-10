"""Human Handoff Agent.

Detects when escalation to human support is needed and routes accordingly.
Provides context for smooth handoff.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("agent_platform.handoff_agent")


class HandoffAgent:
    """Detects and manages handoff to human support."""

    # Patterns that indicate need for human handoff
    HANDOFF_TRIGGERS = {
        "complexity": [
            r"complex",
            r"complicated",
            r"not sure",
            r"confused",
            r"help me",
            r"understand",
        ],
        "frustration": [
            r"frustrated",
            r"angry",
            r"upset",
            r"annoyed",
            r"this isn't working",
            r"still having issues",
        ],
        "escalation": [
            r"manager",
            r"supervisor",
            r"escalate",
            r"urgent",
            r"emergency",
            r"critical",
        ],
        "repeated_request": [
            r"again",
            r"still",
            r"still don't",
            r"asked before",
            r"already told",
        ],
    }

    def __init__(self, support_email: str | None = None):
        self.support_email = support_email or "support@example.com"
        self.handoff_counter = 0

    def should_handoff(
        self, message: str, conversation_turns: int = 0
    ) -> tuple[bool, str]:
        """Determine if conversation should be handed off to human.

        Args:
            message: User's message
            conversation_turns: Number of turns so far in this conversation

        Returns:
            Tuple of (should_handoff, reason)
        """
        import re

        text_l = message.lower()

        # Check for explicit handoff requests
        if re.search(r"speak to|talk to|human|representative|agent", text_l):
            return True, "User explicitly requested human support"

        # Check for frustration indicators
        for category, patterns in self.HANDOFF_TRIGGERS.items():
            for pattern in patterns:
                if re.search(pattern, text_l):
                    if category == "frustration":
                        return True, f"Detected {category}: {pattern}"
                    if category == "escalation":
                        return True, f"Detected {category}: {pattern}"

        # If conversation is going in circles (many turns), escalate
        if conversation_turns > 5:
            return True, "Conversation exceeded 5 turns without resolution"

        return False, ""

    def prepare_handoff_context(
        self,
        session_id: str,
        conversation_history: list[dict[str, str]],
        current_issue: str | None = None,
    ) -> dict[str, Any]:
        """Prepare context for handoff to human support.

        Args:
            session_id: Session ID
            conversation_history: List of prior messages
            current_issue: Current unresolved issue

        Returns:
            Context dict for support agent
        """
        # Summarize conversation
        user_messages = [m["text"] for m in conversation_history if m.get("role") == "user"]
        agent_messages = [m["text"] for m in conversation_history if m.get("role") == "agent"]

        summary = "Conversation Summary:\n"
        if user_messages:
            summary += f"Initial Request: {user_messages[0]}\n"
        if len(user_messages) > 1:
            summary += f"Last Request: {user_messages[-1]}\n"

        context = {
            "session_id": session_id,
            "handoff_reason": current_issue or "User requested human support",
            "conversation_summary": summary,
            "turn_count": len(conversation_history),
            "last_agent_response": agent_messages[-1] if agent_messages else "N/A",
            "support_level": self._determine_support_level(conversation_history),
        }

        self.handoff_counter += 1
        logger.info("Prepared handoff context. Total handoffs: %d", self.handoff_counter)

        return context

    def _determine_support_level(self, conversation_history: list[dict[str, str]]) -> str:
        """Determine required support level.

        Args:
            conversation_history: Prior conversation

        Returns:
            Support level ("tier1", "tier2", "tier3")
        """
        # Analyze complexity
        import re

        all_text = "\n".join([m.get("text", "") for m in conversation_history])

        technical_keywords = [
            r"api",
            r"code",
            r"error",
            r"debug",
            r"integration",
            r"database",
        ]
        urgent_keywords = [r"critical", r"down", r"outage", r"emergency"]

        technical_count = sum(
            1
            for kw in technical_keywords
            if re.search(kw, all_text.lower())
        )
        urgent_count = sum(
            1 for kw in urgent_keywords if re.search(kw, all_text.lower())
        )

        if urgent_count > 0:
            return "tier3"
        if technical_count >= 2:
            return "tier2"

        return "tier1"

    def generate_handoff_message(
        self, context: dict[str, Any]
    ) -> str:
        """Generate user-facing handoff message.

        Args:
            context: Handoff context from prepare_handoff_context

        Returns:
            Message for user
        """
        message = []
        message.append("\n>> **Connecting you to human support...**\n")
        message.append("Thank you for your patience. I'm escalating your request to our support team.")
        message.append(f"Support Level: {context.get('support_level', 'tier1').upper()}\n")
        message.append(f"Your Session ID: `{context.get('session_id')}`\n")
        message.append(
            "Please provide this session ID to the support agent for context."
        )
        message.append(
            f"\nYou can also email us at: {self.support_email}\n"
        )

        return "\n".join(message)

    def create_support_ticket_payload(
        self, context: dict[str, Any]
    ) -> dict[str, Any]:
        """Create a support ticket payload from handoff context.

        Args:
            context: Handoff context

        Returns:
            Ticket payload dict
        """
        return {
            "summary": f"Escalated Support Request - {context.get('session_id')}",
            "description": context.get("conversation_summary", ""),
            "issue_type": "support_escalation",
            "priority": (
                "high" if context.get("support_level") in ["tier2", "tier3"] else "medium"
            ),
            "team": "support",
            "context": {
                "session_id": context.get("session_id"),
                "support_level": context.get("support_level"),
                "turn_count": context.get("turn_count", 0),
            },
        }
