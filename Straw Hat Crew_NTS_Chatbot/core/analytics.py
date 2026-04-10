"""Conversation Analytics and Usage Insights.

Tracks:
- Popular questions and intents
- Application drop-off points
- Ticket categories and priority distribution
- User satisfaction metrics
- Persona-specific patterns
"""

from __future__ import annotations

import logging
from collections import Counter
from dataclasses import dataclass
from typing import Any  # noqa: F401

logger = logging.getLogger("agent_platform.analytics")


@dataclass
class ConversationMetrics:
    """Aggregated metrics from conversations."""

    total_messages: int
    total_sessions: int
    avg_turns_per_session: float
    top_intents: list[tuple[str, int]]
    top_questions: list[tuple[str, int]]
    dropout_points: dict[str, int]  # Step -> count
    ticket_categories: dict[str, int]
    persona_distribution: dict[str, int]
    avg_satisfaction_score: float


class AnalyticsEngine:
    """Tracks and aggregates conversation metrics."""

    def __init__(self):
        self.intents: list[str] = []
        self.questions: list[str] = []
        self.sessions: dict[str, int] = {}  # session_id -> turn_count
        self.dropouts: dict[str, int] = {}  # step -> count
        self.tickets: dict[str, int] = {}  # category -> count
        self.personas: dict[str, int] = {}  # persona -> count
        self.satisfaction_scores: list[float] = []

    def track_intent(self, intent: str) -> None:
        """Track detected intent."""
        self.intents.append(intent)

    def track_message(self, session_id: str) -> None:
        """Track a message in a session."""
        self.sessions[session_id] = self.sessions.get(session_id, 0) + 1

    def track_question(self, question: str) -> None:
        """Track a user question for popular questions analysis."""
        self.questions.append(question.lower()[:100])  # Normalize & truncate

    def track_dropout(self, step: str) -> None:
        """Track application/flow dropout at a specific step.

        Args:
            step: Step name where user dropped off (e.g., "step_3_document_upload")
        """
        self.dropouts[step] = self.dropouts.get(step, 0) + 1

    def track_ticket_creation(self, category: str) -> None:
        """Track ticket creation by category.

        Args:
            category: Ticket category (e.g., "access_request", "bug_report")
        """
        self.tickets[category] = self.tickets.get(category, 0) + 1

    def track_persona(self, persona: str) -> None:
        """Track user persona distribution.

        Args:
            persona: Persona type ("end_user", "business_user", "admin")
        """
        self.personas[persona] = self.personas.get(persona, 0) + 1

    def track_satisfaction(self, score: float) -> None:
        """Track user satisfaction score (0-5).

        Args:
            score: Satisfaction score
        """
        self.satisfaction_scores.append(max(0.0, min(5.0, score)))

    def get_metrics(self) -> ConversationMetrics:
        """Get aggregated metrics.

        Returns:
            ConversationMetrics with current stats
        """
        intent_counter = Counter(self.intents)
        question_counter = Counter(self.questions)
        avg_turns = (
            sum(self.sessions.values()) / len(self.sessions)
            if self.sessions
            else 0.0
        )
        avg_satisfaction = (
            sum(self.satisfaction_scores) / len(self.satisfaction_scores)
            if self.satisfaction_scores
            else 0.0
        )

        return ConversationMetrics(
            total_messages=sum(self.sessions.values()),
            total_sessions=len(self.sessions),
            avg_turns_per_session=avg_turns,
            top_intents=intent_counter.most_common(5),
            top_questions=question_counter.most_common(5),
            dropout_points=dict(sorted(self.dropouts.items(), key=lambda x: -x[1])),
            ticket_categories=dict(
                sorted(self.tickets.items(), key=lambda x: -x[1])
            ),
            persona_distribution=self.personas,
            avg_satisfaction_score=avg_satisfaction,
        )

    def generate_report(self) -> str:
        """Generate human-readable analytics report.

        Returns:
            Formatted report string
        """
        metrics = self.get_metrics()
        report = []
        report.append("\n" + "=" * 60)
        report.append("CONVERSATION ANALYTICS REPORT")
        report.append("=" * 60)
        report.append(f"Total Sessions: {metrics.total_sessions}")
        report.append(f"Total Messages: {metrics.total_messages}")
        report.append(f"Avg Turns/Session: {metrics.avg_turns_per_session:.2f}")
        report.append(f"Avg Satisfaction: {metrics.avg_satisfaction_score:.2f}/5.0")

        report.append("\n--- TOP INTENTS ---")
        for intent, count in metrics.top_intents:
            report.append(f"  {intent}: {count}")

        report.append("\n--- TOP QUESTIONS ---")
        for question, count in metrics.top_questions[:3]:
            report.append(f"  [{count}x] {question[:50]}...")

        report.append("\n--- DROPOUT POINTS (Flow Abandonment) ---")
        for step, count in metrics.dropout_points.items():
            report.append(f"  {step}: {count} users")

        report.append("\n--- TICKET CATEGORIES ---")
        for category, count in metrics.ticket_categories.items():
            report.append(f"  {category}: {count}")

        report.append("\n--- PERSONA DISTRIBUTION ---")
        for persona, count in metrics.persona_distribution.items():
            report.append(f"  {persona}: {count}")

        report.append("=" * 60 + "\n")
        return "\n".join(report)
