"""End-User Support Agent: progressive form filling and validation."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Dict

logger = logging.getLogger("agent_platform.support")


@dataclass
class AppForm:
    name: str | None = None
    description: str | None = None
    privacy: str | None = None  # 'public' or 'private'
    owner_email: str | None = None


class SupportAgent:
    def __init__(self, memory: Any, feedback_service: Any | None = None):
        self.memory = memory
        self.feedback_service = feedback_service

    def _get_state(self, session_id: str) -> AppForm:
        session = self.memory.create_session(session_id)
        form = session.metadata.get("app_form")
        if not form:
            form = AppForm()
            session.metadata["app_form"] = form
        return form

    def suggest_solution(self, session_id: str, message: str) -> Dict[str, Any]:
        """Make a suggestion based on the current form state or the message.

        Returns {"suggestion": str, "confidence": float, "source": str}
        """
        form = self._get_state(session_id)
        if (
            "create" in message.lower()
            and form.name
            and form.description
            and form.owner_email
        ):
            suggestion = (
                f"Create application '{form.name}' with owner {form.owner_email}"
            )
            return {
                "suggestion": suggestion,
                "confidence": 0.92,
                "source": "progressive_form_state",
            }
        # fallback: suggest next step
        suggestion = "Collect application details step-by-step (name, description, privacy, owner)."
        return {
            "suggestion": suggestion,
            "confidence": 0.6,
            "source": "conversation_state",
        }

    def handle_user_input(self, session_id: str, message: str) -> Dict[str, Any]:
        """Process a user message in the context of the app creation flow.

        Returns a dict with a `reply` and optionally `completed` boolean and `payload`.
        Includes smart defaults and progressive disclosure.
        """
        form = self._get_state(session_id)

        # Quick handling for KYC upload confirmations
        mlow = message.strip().lower()
        if "kyc" in mlow or "uploaded" in mlow:
            session = self.memory.create_session(session_id)
            session.metadata["kyc_provided"] = True
            return {
                "reply": "Thanks — I have recorded that KYC documents were provided.",
                "note": "kyc_recorded",
            }

        # Smart default example: prefill privacy if common
        # For demo we choose 'Private' as a safe default.
        if not form.privacy and (not form.description):
            # when asking for privacy later, we will propose a default
            pass

        # Very simple state machine with progressive disclosure
        if not form.name:
            # ask for name or validate provided name
            if len(message.strip()) >= 3:
                form.name = message.strip()[:100]
                reply = f"Got it. What's a short description of the application '{form.name}'?"
                return {"reply": reply}
            else:
                return {
                    "reply": "Please provide a name for the application (at least 3 characters)."
                }

        if not form.description:
            if len(message.strip()) >= 10:
                form.description = message.strip()[:1000]
                # Provide a smart default suggestion for privacy
                reply = "Is this application Public or Private? Most users choose 'Private'."
                return {"reply": reply}
            else:
                return {
                    "reply": "Please provide a short description (at least 10 characters)."
                }

        if not form.privacy:
            m = message.strip().lower()
            if m in ("public", "private"):
                form.privacy = m
                reply = "Who should be the owner of this application? (Please provide an email address)"
                return {"reply": reply}
            else:
                # If user doesn't directly say, offer smart default explicitly
                return {
                    "reply": "Please reply with either 'Public' or 'Private'. (Most users choose 'Private')"
                }

        if not form.owner_email:
            email = message.strip()
            if "@" in email and "." in email:
                form.owner_email = email
                # Completed
                summary = f"Application Summary:\nName: {form.name}\nDescription: {form.description}\nPrivacy: {form.privacy}\nOwner: {form.owner_email}\n\nWould you like to submit this for creation? (yes/no)"
                return {"reply": summary, "completed": True, "payload": form.__dict__}
            else:
                return {
                    "reply": "Please provide a valid email address for the application owner."
                }

        # If user answered post-summary
        if message.strip().lower() in ("yes", "y", "submit"):
            # Policy-aware check: require KYC for public apps
            session = self.memory.create_session(session_id)
            form = self._get_state(session_id)
            if form.privacy == "public" and not session.metadata.get("kyc_provided"):
                reply = "I cannot create a public application without mandatory KYC documents. Please upload or confirm required KYC."
                return {"reply": reply, "submitted": False, "policy_block": True}

            # In a real system we'd call a provisioning workflow here.
            reply = "Thanks! I've submitted your request for provisioning. You'll receive an update by email."
            # On submit, clear form
            session.metadata.pop("app_form", None)
            # store success in feedback patterns
            if self.feedback_service:
                self.feedback_service.record_feedback(
                    session_id, "app_creation", True, note="submitted"
                )
            return {"reply": reply, "submitted": True}

        return {
            "reply": "Okay, I didn't change anything. Would you like to submit the request? (yes/no)"
        }

    def record_feedback(
        self, session_id: str, topic: str, helpful: bool, note: str | None = None
    ):
        if self.feedback_service:
            self.feedback_service.record_feedback(session_id, topic, helpful, note=note)

    def executive_summary(self, session_id: str) -> str:
        session = self.memory.create_session(session_id)
        turns = session.turns[-8:]
        user_lines = [t.text for t in turns if t.role == "user"]
        agent_lines = [t.text for t in turns if t.role == "agent"]
        summary = "Executive Summary:\n"
        summary += "Problem: " + (user_lines[-1] if user_lines else "n/a") + "\n"
        summary += (
            "Actions taken: "
            + (
                agent_lines[-3]
                if len(agent_lines) >= 3
                else (agent_lines[-1] if agent_lines else "n/a")
            )
            + "\n"
        )
        summary += "Recommended next steps: Create ticket or escalate to team lead."
        return summary
