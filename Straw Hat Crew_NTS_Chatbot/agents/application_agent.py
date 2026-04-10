"""Application Guidance Agent.

Provides step-by-step guidance for filling out applications.
Tracks progress, validates fields, and provides helpful hints.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger("agent_platform.application_agent")


@dataclass
class ApplicationStep:
    """Definition of an application step."""

    step_number: int
    title: str
    description: str
    fields: list[str]
    validation_hints: dict[str, str]  # field -> hint
    required: bool = True


@dataclass
class ApplicationProgress:
    """Tracks user progress through application."""

    total_steps: int
    current_step: int = 1
    completed_steps: list[int] = field(default_factory=list)
    collected_data: dict[str, Any] = field(default_factory=dict)

    def get_completion_percentage(self) -> float:
        """Get completion percentage (0-100)."""
        return (len(self.completed_steps) / self.total_steps) * 100

    def is_complete(self) -> bool:
        """Check if application is complete."""
        return len(self.completed_steps) == self.total_steps


class ApplicationGuidanceAgent:
    """Guides users through application step-by-step."""

    # Define standard application steps
    MEMBERSHIP_APPLICATION_STEPS = [
        ApplicationStep(
            step_number=1,
            title="Personal Information",
            description="Provide your basic information",
            fields=["first_name", "last_name", "email", "phone"],
            validation_hints={
                "email": "Please provide a valid email address",
                "phone": "Phone should be in format +1-XXX-XXX-XXXX",
            },
        ),
        ApplicationStep(
            step_number=2,
            title="Address Verification",
            description="Provide your current address",
            fields=["street", "city", "state", "zip", "country"],
            validation_hints={
                "zip": "Please provide a valid ZIP code",
            },
        ),
        ApplicationStep(
            step_number=3,
            title="Document Upload",
            description="Upload required identity documents",
            fields=["id_document", "address_proof"],
            validation_hints={
                "id_document": "Upload a government-issued photo ID (JPG, PNG, PDF)",
                "address_proof": "Upload a utility bill or lease (not older than 3 months)",
            },
        ),
        ApplicationStep(
            step_number=4,
            title="Agreements",
            description="Accept terms and conditions",
            fields=["accept_terms", "accept_privacy"],
            validation_hints={
                "accept_terms": "You must accept the Terms of Service to proceed",
                "accept_privacy": "You must accept the Privacy Policy to proceed",
            },
        ),
        ApplicationStep(
            step_number=5,
            title="Review & Submit",
            description="Review your information and submit",
            fields=["review_complete"],
            validation_hints={
                "review_complete": "Please verify all information is correct before submitting",
            },
        ),
    ]

    def __init__(self):
        self.progress: dict[str, ApplicationProgress] = {}

    def start_application(
        self, session_id: str, app_type: str = "membership"
    ) -> dict[str, Any]:
        """Start a new application.

        Args:
            session_id: Session ID
            app_type: Application type ("membership", "access_request", etc)

        Returns:
            Response with first step
        """
        if app_type != "membership":
            return {"error": f"Application type '{app_type}' not supported"}

        progress = ApplicationProgress(
            total_steps=len(self.MEMBERSHIP_APPLICATION_STEPS),
            current_step=1,
        )
        self.progress[session_id] = progress

        step = self.MEMBERSHIP_APPLICATION_STEPS[0]
        return self._get_step_response(session_id, step)

    def _get_step_response(self, session_id: str, step: ApplicationStep) -> dict[str, Any]:
        """Format step response for user."""
        progress = self.progress.get(session_id)

        return {
            "step": step.step_number,
            "title": step.title,
            "description": step.description,
            "fields": step.fields,
            "validation_hints": step.validation_hints,
            "progress": f"{step.step_number}/{len(self.MEMBERSHIP_APPLICATION_STEPS)}",
            "completion_percentage": (
                progress.get_completion_percentage() if progress else 0
            ),
            "message": f"Step {step.step_number} of {len(self.MEMBERSHIP_APPLICATION_STEPS)}: {step.title}",
        }

    def submit_step(
        self, session_id: str, step_number: int, data: dict[str, Any]
    ) -> dict[str, Any]:
        """Submit data for a step.

        Args:
            session_id: Session ID
            step_number: Step number (1-indexed)
            data: User-provided data for this step

        Returns:
            Response indicating success/validation errors or next step
        """
        if session_id not in self.progress:
            return {"error": "Application not found"}

        progress = self.progress[session_id]

        if step_number > len(self.MEMBERSHIP_APPLICATION_STEPS):
            return {"error": f"Invalid step {step_number}"}

        step = self.MEMBERSHIP_APPLICATION_STEPS[step_number - 1]

        # Validate required fields
        missing = [f for f in step.fields if f not in data or not data[f]]
        if missing:
            hints = [step.validation_hints.get(f, f"Please provide {f}") for f in missing]
            return {
                "status": "validation_error",
                "step": step_number,
                "errors": dict(zip(missing, hints)),
            }

        # Store data
        progress.collected_data.update(data)
        progress.completed_steps.append(step_number)

        # Check if complete
        if step_number == len(self.MEMBERSHIP_APPLICATION_STEPS):
            progress.current_step = len(self.MEMBERSHIP_APPLICATION_STEPS)
            return {
                "status": "complete",
                "message": "Application submitted successfully!",
                "data": progress.collected_data,
            }

        # Move to next step
        next_step_num = step_number + 1
        progress.current_step = next_step_num
        next_step = self.MEMBERSHIP_APPLICATION_STEPS[next_step_num - 1]

        return {
            "status": "next_step",
            "message": f"Great! Moving to step {next_step_num}",
            **self._get_step_response(session_id, next_step),
        }

    def get_progress(self, session_id: str) -> dict[str, Any]:
        """Get current progress for session.

        Args:
            session_id: Session ID

        Returns:
            Progress information
        """
        if session_id not in self.progress:
            return {"error": "Application not found"}

        progress = self.progress[session_id]
        return {
            "current_step": progress.current_step,
            "total_steps": progress.total_steps,
            "completed_steps": progress.completed_steps,
            "completion_percentage": progress.get_completion_percentage(),
            "is_complete": progress.is_complete(),
            "collected_data_fields": len(progress.collected_data),
        }

    def get_step_guidance(self, step_number: int) -> dict[str, Any]:
        """Get detailed guidance for a specific step.

        Args:
            step_number: Step number (1-indexed)

        Returns:
            Detailed guidance
        """
        if step_number < 1 or step_number > len(self.MEMBERSHIP_APPLICATION_STEPS):
            return {"error": f"Step {step_number} not found"}

        step = self.MEMBERSHIP_APPLICATION_STEPS[step_number - 1]

        guidance: dict[str, Any] = {
            "step": step_number,
            "title": step.title,
            "description": step.description,
            "fields": {},
        }

        for fld in step.fields:
            guidance["fields"][fld] = {
                "required": step.required,
                "hint": step.validation_hints.get(fld, f"Please provide {fld}"),
            }

        return guidance
