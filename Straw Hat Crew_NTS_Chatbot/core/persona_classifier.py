"""User Persona Detection and Classification.

This module automatically classifies users as:
- End User (non-technical applicants/members)
- Business User (ops/support/SME)
- Admin

Classification happens in the first 1-2 messages and is stored in thread context.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger("agent_platform.persona")


@dataclass
class PersonaProfile:
    """User persona with role and context."""

    persona: str  # "end_user", "business_user", "admin"
    confidence: float  # 0.0-1.0
    reasoning: str
    context: dict[str, Any]  # Additional metadata


# Keywords and patterns for persona detection
_PERSONA_KEYWORDS = {
    "admin": [
        r"admin",
        r"administrator",
        r"manage access",
        r"grant permissions",
        r"audit log",
        r"compliance",
    ],
    "business_user": [
        r"support",
        r"ops",
        r"sme|subject matter expert",
        r"documentation",
        r"policy",
        r"internal",
        r"procedure",
        r"process",
    ],
    "end_user": [
        r"apply",
        r"member",
        r"membership",
        r"onboard",
        r"help me",
        r"how do i",
        r"create account",
        r"sign up",
    ],
}


def detect_persona(
    message: str, context: dict[str, Any] | None = None
) -> PersonaProfile:
    """Detect user persona from message.

    Args:
        message: User's message
        context: Optional context dict with prior persona hints

    Returns:
        PersonaProfile with persona, confidence, and reasoning
    """
    context = context or {}
    text_l = message.lower()

    # If persona already cached, use it
    if context.get("persona"):
        return PersonaProfile(
            persona=context["persona"],
            confidence=0.95,
            reasoning="cached from prior messages",
            context=context,
        )

    scores = {k: 0 for k in _PERSONA_KEYWORDS}
    for persona, patterns in _PERSONA_KEYWORDS.items():
        for pat in patterns:
            if re.search(pat, text_l):
                scores[persona] += 1

    best = max(scores.items(), key=lambda kv: kv[1])
    persona, count = best

    if count == 0:
        # Default to end_user if ambiguous
        return PersonaProfile(
            persona="end_user",
            confidence=0.3,
            reasoning="no keyword matched; defaulting to end_user",
            context={**context, "persona": "end_user"},
        )

    total = sum(scores.values())
    confidence = min(0.5 + (count / (total + 1)), 0.98) if total > 0 else 0.6
    reasoning = f"matched {count} keyword(s) for persona '{persona}'"

    return PersonaProfile(
        persona=persona,
        confidence=confidence,
        reasoning=reasoning,
        context={**context, "persona": persona},
    )


def get_persona_mode(persona: str) -> dict[str, Any]:
    """Get behavior settings for a specific persona.

    Returns mode settings: verbosity, language_level, access_level, etc.
    """
    modes = {
        "end_user": {
            "verbosity": "simple",
            "language_level": "5",  # ELI5 compatible
            "access_level": "public",
            "show_internals": False,
            "allow_admin": False,
            "checklist_generation": True,
            "step_tracking": True,
        },
        "business_user": {
            "verbosity": "detailed",
            "language_level": "technical",
            "access_level": "internal",
            "show_internals": True,
            "allow_admin": False,
            "checklist_generation": True,
            "step_tracking": True,
        },
        "admin": {
            "verbosity": "comprehensive",
            "language_level": "technical",
            "access_level": "admin",
            "show_internals": True,
            "allow_admin": True,
            "checklist_generation": True,
            "step_tracking": True,
        },
    }
    return modes.get(persona, modes["end_user"])
