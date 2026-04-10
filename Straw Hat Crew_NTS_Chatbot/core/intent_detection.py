"""Lightweight intent detection module.

This is a rule-based intent detector with confidence scores for demo purposes. Replace with
an ML-based classifier for production scenarios.
"""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class IntentResult:
    intent: str
    confidence: float
    reasoning: str


# Simple keyword-based rules
_INTENT_KEYWORDS = {
    "support": [r"help", r"how do i", r"setup", r"create application", r"create.*app"],
    "documentation": [
        r"doc",
        r"documentation",
        r"confluence",
        r"policy",
        r"how to",
        r"onboard",
        r"onboarding",
    ],
    "issue_report": [
        r"bug",
        r"error",
        r"crash",
        r"slow",
        r"not working",
        r"access denied",
        r"cannot",
    ],
}


def detect_intent(text: str) -> IntentResult:
    text_l = text.lower()

    # Prioritize known single-purpose keywords
    if re.search(r"onboard|onboarding", text_l):
        return IntentResult(
            intent="documentation",
            confidence=0.9,
            reasoning="matched onboarding keyword",
        )

    scores = {k: 0 for k in _INTENT_KEYWORDS}

    for intent, patterns in _INTENT_KEYWORDS.items():
        for pat in patterns:
            if re.search(pat, text_l):
                scores[intent] += 1

    best = max(scores.items(), key=lambda kv: kv[1])
    intent, count = best
    if count == 0:
        return IntentResult(
            intent="unknown", confidence=0.35, reasoning="no keyword matched"
        )

    # heuristic confidence
    total = sum(scores.values())
    confidence = min(0.5 + (count / (total + 1)), 0.98) if total > 0 else 0.6
    reasoning = f"matched {count} keyword(s) for intent '{intent}'"
    return IntentResult(intent=intent, confidence=confidence, reasoning=reasoning)
