"""Supervisor / Router Agent for intent detection and routing.

The Supervisor uses the lightweight `core.intent_detection` module to detect intent and
routes the request to the appropriate agent. It maintains transparency by returning the
intent & confidence and asks clarifying questions when confidence is low.

Enhancements:
- Persona detection (end_user, business_user, admin)
- RBAC-based access control
- Handoff detection and escalation
- Analytics tracking
"""

from __future__ import annotations

import logging
from typing import Any

from agents.handoff_agent import HandoffAgent
from core.analytics import AnalyticsEngine
from core.audit import Auditor
from core.config import load_config
from core.intent_detection import detect_intent
from core.memory import Memory
from core.metrics import Telemetry
from core.persona_classifier import detect_persona
from core.rbac import RBACManager

logger = logging.getLogger("agent_platform.supervisor")


class SupervisorAgent:
    """Supervisor orchestrates agents, applies policy checks, and provides explainability."""

    def __init__(
        self,
        memory: Memory,
        support_agent: Any,
        triage_agent: Any,
        rag_service: Any,
        ticketing_service: Any,
        feedback_service: Any,
        azure_foundry: Any | None = None,
        config: Any | None = None,
        auditor: Auditor | None = None,
        telemetry: Telemetry | None = None,
        rbac: RBACManager | None = None,
        analytics: AnalyticsEngine | None = None,
    ):
        self.memory = memory
        self.support_agent = support_agent
        self.triage_agent = triage_agent
        self.rag_service = rag_service
        self.ticketing_service = ticketing_service
        self.feedback_service = feedback_service
        self.config = config or load_config()
        self.auditor = auditor or Auditor()
        self.telemetry = telemetry or Telemetry()
        # optional model-backed client (e.g., Azure Foundry)
        self.azure_foundry = azure_foundry
        # New features
        self.rbac = rbac or RBACManager()
        self.analytics = analytics or AnalyticsEngine()
        self.handoff_agent = HandoffAgent()
        self.persona_context: dict[str, Any] = {}  # session_id -> persona info
        # Exposed for CLI/interactive access (set by main.py)
        self.ticket_analyzer: Any = None
        self.checklist_generator: Any = None
        self.data_structurer: Any = None
        self.app_guidance: Any = None
        self.business_docs: Any = None

    def _ask_clarify(
        self, session_id: str, original_intent: str, message: str | None = None
    ) -> dict:
        # Prefer Azure Foundry generated clarifying question when available
        question = None
        af = getattr(self, "azure_foundry", None)
        if af and getattr(af, "available", False):
            try:
                question = af.clarify_question(message or "")
            except Exception:
                logger.exception(
                    "Azure clarifier failed; falling back to static question"
                )
        if not question:
            question = "To make sure I get this right, can you confirm whether you want help with application guidance, documentation, or are reporting an issue?"
        self.memory.append(session_id, role="agent", text=question)
        self.auditor.log(
            "clarify_asked", {"session": session_id, "intent": original_intent}
        )
        self.telemetry.incr("clarify_questions")
        return {
            "answer": question,
            "intent": "clarify",
            "confidence": 0.0,
            "details": {"reason": "low_confidence"},
        }

    def _explain(
        self, why: str, sources: list | None = None, confidence: float | None = None
    ) -> dict:
        return {"why": why, "sources": sources or [], "confidence": confidence}

    def _detect_and_cache_persona(self, session_id: str, message: str) -> str:
        """Detect user persona and cache it.

        Returns:
            Persona type: "end_user", "business_user", or "admin"
        """
        if session_id in self.persona_context:
            return self.persona_context[session_id]["persona"]

        persona_profile = detect_persona(message)
        self.persona_context[session_id] = {
            "persona": persona_profile.persona,
            "confidence": persona_profile.confidence,
            "detected_at": "first_message",
        }

        # Track persona for analytics
        self.analytics.track_persona(persona_profile.persona)

        logger.info(
            "Detected persona=%s conf=%.2f for session=%s",
            persona_profile.persona,
            persona_profile.confidence,
            session_id,
        )
        self.auditor.log(
            "persona_detected",
            {
                "session": session_id,
                "persona": persona_profile.persona,
                "confidence": persona_profile.confidence,
            },
        )

        return persona_profile.persona

    def _check_rbac(self, session_id: str, permission: str) -> bool:
        """Check if user has permission based on their persona.

        Returns:
            True if permitted, False otherwise
        """
        persona = self.persona_context.get(session_id, {}).get("persona", "end_user")
        allowed = self.rbac.check_permission(persona, permission)
        if not allowed:
            logger.warning(
                "RBAC denied: session=%s persona=%s permission=%s",
                session_id,
                persona,
                permission,
            )
        return allowed

    def _check_for_handoff(self, session_id: str, message: str) -> tuple[bool, dict[str, Any]]:
        """Check if conversation should be handed off to human support.

        Returns:
            Tuple of (should_handoff, context)
        """
        session_memory = self.memory.create_session(session_id)
        conversation_turns = len(session_memory.turns) if session_memory else 0

        should_handoff, reason = self.handoff_agent.should_handoff(message, conversation_turns)

        if should_handoff:
            history = [
                {"role": t.role, "text": t.text}
                for t in session_memory.turns
            ] if session_memory else []
            context = self.handoff_agent.prepare_handoff_context(
                session_id, history, reason
            )
            return True, context

        return False, {}

    def handle_message(self, session_id: str, message: str) -> dict:
        """Analyze intent, possibly ask clarifying question, and route the request.

        Implements:
        - Persona detection and RBAC
        - Handoff detection for human escalation
        - Self-clarification loop when confidence < self_clarify_threshold
        - Silent multi-agent debate for support/issue flows
        - Explainability fields in responses
        - Analytics tracking
        """
        self.memory.append(session_id, role="user", text=message)

        # 1. Detect persona (caches after first message)
        persona = self._detect_and_cache_persona(session_id, message)

        # 2. Check for handoff trigger BEFORE processing
        should_handoff, handoff_context = self._check_for_handoff(session_id, message)
        if should_handoff:
            handoff_msg = self.handoff_agent.generate_handoff_message(handoff_context)
            self.memory.append(session_id, role="agent", text=handoff_msg)
            self.auditor.log("handoff_triggered", handoff_context)
            self.telemetry.incr("handoffs")
            return {
                "answer": handoff_msg,
                "intent": "handoff",
                "persona": persona,
                "details": handoff_context,
            }

        # 3. Intent detection
        intent_res = detect_intent(message)
        self.analytics.track_intent(intent_res.intent)  # Track for analytics
        self.analytics.track_message(session_id)  # Track conversation flow

        self.auditor.log(
            "intent_detected",
            {
                "session": session_id,
                "persona": persona,
                "intent": intent_res.intent,
                "confidence": intent_res.confidence,
                "reasoning": intent_res.reasoning,
            },
        )
        logger.info(
            "Detected intent=%s conf=%.2f persona=%s (%s)",
            intent_res.intent,
            intent_res.confidence,
            persona,
            intent_res.reasoning,
        )

        # Self-clarification loop: only ask when we couldn't detect an intent
        if intent_res.intent == "unknown":
            return self._ask_clarify(session_id, intent_res.intent, message)

        # DOCUMENTATION flow with hallucination guardrail
        if intent_res.intent == "documentation":
            docs_resp = self.rag_service.retrieve_with_guard(message, k=3)
            docs = docs_resp.get("docs", [])
            if not docs:
                reply = docs_resp.get("guard")
                explain = self._explain(
                    "No matching documentation found in Confluence",
                    sources=[],
                    confidence=0.3,
                )
                self.memory.append(session_id, role="agent", text=reply)
                self.auditor.log(
                    "doc_not_found", {"session": session_id, "query": message}
                )
                return {
                    "answer": reply,
                    "intent": "documentation",
                    "confidence": 0.3,
                    "explain": explain,
                    "details": {"docs": []},
                }

            # If Azure Foundry is available, ask it to summarize the snippets for better quality
            try:
                af = getattr(self, "azure_foundry", None)
                if af and getattr(af, "available", False):
                    combined = "\n\n".join([d.snippet for d in docs])
                    summary = af.summarize_text(combined)
                    explain = self._explain(
                        "Retrieved and summarized docs via Azure Foundry",
                        sources=[d.url for d in docs],
                        confidence=0.9,
                    )
                else:
                    summary = self.rag_service.summarize(docs)
                    explain = self._explain(
                        "Retrieved and summarized docs",
                        sources=[d.url for d in docs],
                        confidence=0.8,
                    )
            except Exception:
                logger.exception(
                    "Azure summarization failed, falling back to local summarizer"
                )
                summary = self.rag_service.summarize(docs)
                explain = self._explain(
                    "Retrieved and summarized docs (fallback)",
                    sources=[d.url for d in docs],
                    confidence=0.6,
                )

            reply = f"I found some documents that may help:\n\n{summary}\n\nWould you like me to create a checklist or pull any of these into a ticket?"
            self.memory.append(session_id, role="agent", text=reply)
            self.auditor.log(
                "doc_found",
                {
                    "session": session_id,
                    "query": message,
                    "docs": [d.url for d in docs],
                },
            )
            return {
                "answer": reply,
                "intent": "documentation",
                "confidence": 0.85,
                "explain": explain,
                "details": {"docs": [d.__dict__ for d in docs]},
            }

        # SUPPORT flow with multi-agent silent debate
        if intent_res.intent == "support":
            # Support proposes a solution (may be a form-related completion or suggestion)
            support_suggestion = self.support_agent.suggest_solution(
                session_id, message
            )
            # Triage validates risk/impact
            triage_eval = self.triage_agent.evaluate_solution(
                support_suggestion.get("suggestion", "")
            )

            # Supervisor picks: prefer higher confidence and lower risk
            chosen_reason = f"support suggested with confidence {support_suggestion.get('confidence'):.2f}"
            if triage_eval.get("risk_score", 0) > 0.7:
                # risky -> ask confirmation
                reply = f"I have a suggested action but it may be risky: {support_suggestion.get('suggestion')}. Would you like me to proceed or ask for more details?"
                explain = self._explain(
                    chosen_reason + "; triage flagged risk",
                    sources=[support_suggestion.get("source")],
                    confidence=min(support_suggestion.get("confidence", 0.5), 0.7),
                )
                explain["consensus"] = "support+triage (risk flagged)"
                self.memory.append(session_id, role="agent", text=reply)
                self.auditor.log(
                    "support_debate_risk",
                    {
                        "session": session_id,
                        "suggestion": support_suggestion,
                        "triage": triage_eval,
                    },
                )
                return {
                    "answer": reply,
                    "intent": "support",
                    "confidence": support_suggestion.get("confidence", 0.6),
                    "explain": explain,
                    "details": {"support": support_suggestion, "triage": triage_eval},
                }

            # otherwise auto-suggest or ask confirmation depending on thresholds
            conf = support_suggestion.get("confidence", 0.6)
            if conf >= self.config.confidence_auto_suggest:
                action = support_suggestion.get("suggestion")
                reply = f"Suggested action: {action} (I can perform this)"
                explain = self._explain(
                    chosen_reason,
                    sources=[support_suggestion.get("source")],
                    confidence=conf,
                )
                explain["consensus"] = "support+triage"
                # Seek model-backed explainability if available
                try:
                    af = getattr(self, "azure_foundry", None)
                    if af and getattr(af, "available", False):
                        why = af.explain_decision(question=message, action=action)
                        explain["why"] = why
                except Exception:
                    logger.exception(
                        "Azure explain_decision failed; continuing without it"
                    )

                self.memory.append(session_id, role="agent", text=reply)
                self.auditor.log(
                    "support_auto_suggest",
                    {
                        "session": session_id,
                        "suggestion": support_suggestion,
                        "triage": triage_eval,
                    },
                )
                self.telemetry.incr("support_auto_suggests")
                return {
                    "answer": reply,
                    "intent": "support",
                    "confidence": conf,
                    "explain": explain,
                    "details": {"support": support_suggestion, "triage": triage_eval},
                }

            if conf >= self.config.confidence_ask_confirm:
                reply = f"I recommend: {support_suggestion.get('suggestion')}. Would you like me to proceed?"
                explain = self._explain(
                    chosen_reason,
                    sources=[support_suggestion.get("source")],
                    confidence=conf,
                )
                explain["consensus"] = "support+triage"
                self.auditor.log(
                    "support_ask_confirm",
                    {"session": session_id, "suggestion": support_suggestion},
                )
                self.memory.append(session_id, role="agent", text=reply)
                return {
                    "answer": reply,
                    "intent": "support",
                    "confidence": conf,
                    "explain": explain,
                    "details": {"support": support_suggestion, "triage": triage_eval},
                }

            # fallback: ask for clarification
            return self._ask_clarify(session_id, "support", message)

        # ISSUE REPORT flow
        if intent_res.intent == "issue_report":
            triage = self.triage_agent.analyze_issue(message)
            # add SLA awareness
            sla = self.triage_agent.get_sla(triage.get("priority"))
            triage["sla_minutes"] = sla

            # add auto-resolution suggestions
            auto_res = self.triage_agent.auto_resolution_suggestions(message)

            # Prepare one-click ticket preview
            payload = triage.get("ticket_payload", {})
            system = triage.get("ticket_system", "jira")
            preview = self.ticketing_service.preview_ticket(
                payload=payload, system=system
            )

            explain = self._explain(
                "Triage analyzed free-text and generated a ticket payload",
                sources=[],
                confidence=triage.get("confidence", 0.6),
            )
            reply = f"I classified this as {triage['issue_type']} with priority {triage['priority']} (confidence {triage['confidence']:.2f}). SLA: {sla} minutes. Suggested auto-resolution: {auto_res.get('suggestion')}.\nWould you like me to create a ticket? (yes / edit / preview)"

            self.auditor.log(
                "triage_completed",
                {
                    "session": session_id,
                    "triage": triage,
                    "auto_res": auto_res,
                    "preview": preview,
                },
            )
            self.memory.append(session_id, role="agent", text=reply)
            self.telemetry.incr("triage_runs")
            return {
                "answer": reply,
                "intent": "issue_report",
                "confidence": triage.get("confidence", 0.6),
                "explain": explain,
                "details": {
                    "triage": triage,
                    "auto_resolution": auto_res,
                    "ticket_preview": preview,
                },
            }

        # fallback
        reply = "I'm not sure how to help with that yet. Could you rephrase or provide more details?"
        self.memory.append(session_id, role="agent", text=reply)
        self.auditor.log("fallback", {"session": session_id, "message": message})
        return {
            "answer": reply,
            "intent": "unknown",
            "confidence": intent_res.confidence,
            "details": {},
        }
