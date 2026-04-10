"""Checklist Generator for Document Requirements.

Creates downloadable/shareable checklists based on use case and application type.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("agent_platform.checklist")


class ChecklistGenerator:
    """Generates requirement checklists for different application types."""

    CHECKLISTS = {
        "individual_membership": {
            "title": "Individual Membership Application Checklist",
            "description": "Required documents and steps for individual membership",
            "items": [
                {
                    "category": "Identity",
                    "items": [
                        "Government-issued photo ID (valid, not expired)",
                        "Proof of address (utility bill, lease, etc., not older than 3 months)",
                    ],
                },
                {
                    "category": "Personal Information",
                    "items": [
                        "Full legal name",
                        "Date of birth",
                        "Email address",
                        "Phone number",
                    ],
                },
                {
                    "category": "Legal",
                    "items": [
                        "Accept Terms and Conditions",
                        "Accept Privacy Policy",
                    ],
                },
            ],
            "estimated_time": "10-15 minutes",
        },
        "corporate_membership": {
            "title": "Corporate Membership Application Checklist",
            "description": "Required documents for corporate/business membership",
            "items": [
                {
                    "category": "Business Registration",
                    "items": [
                        "Certificate of Incorporation or Business License",
                        "Tax ID (EIN in US)",
                        "Articles of Organization/Incorporation",
                    ],
                },
                {
                    "category": "Authority",
                    "items": [
                        "Authorized Signatory documentation",
                        "Board resolution (if applicable)",
                    ],
                },
                {
                    "category": "Business Information",
                    "items": [
                        "Official business name",
                        "Registered business address",
                        "Company phone and email",
                        "Business website (if applicable)",
                    ],
                },
                {
                    "category": "Legal",
                    "items": [
                        "Accept Terms and Conditions",
                        "Accept Privacy Policy",
                    ],
                },
            ],
            "estimated_time": "20-30 minutes",
        },
        "application_creation": {
            "title": "Application Creation Checklist",
            "description": "Steps and requirements to create a new application",
            "items": [
                {
                    "category": "Planning",
                    "items": [
                        "Determine application purpose and use case",
                        "Identify required integrations",
                        "Define expected user base",
                    ],
                },
                {
                    "category": "Setup",
                    "items": [
                        "Choose unique application name",
                        "Select application type",
                        "Configure basic settings",
                    ],
                },
                {
                    "category": "Security",
                    "items": [
                        "Set authentication method",
                        "Configure access controls",
                        "Set API credentials",
                    ],
                },
                {
                    "category": "Access Request",
                    "items": [
                        "Submit access request to IAM team",
                        "Wait for approval (typically 1-2 business days)",
                    ],
                },
                {
                    "category": "Deployment",
                    "items": [
                        "Deploy to staging",
                        "Test all features",
                        "Deploy to production",
                    ],
                },
            ],
            "estimated_time": "3-5 days",
        },
        "support_request": {
            "title": "Support Request Checklist",
            "description": "Information to provide when submitting a support request",
            "items": [
                {
                    "category": "Issue Description",
                    "items": [
                        "Clear description of the problem",
                        "Steps to reproduce (if applicable)",
                        "Expected vs. actual behavior",
                    ],
                },
                {
                    "category": "Environment",
                    "items": [
                        "Application/environment name",
                        "Affected component",
                        "Timestamp when issue occurred",
                    ],
                },
                {
                    "category": "Impact",
                    "items": [
                        "Number of affected users",
                        "Business impact description",
                        "Is it blocking production?",
                    ],
                },
                {
                    "category": "Documentation",
                    "items": [
                        "Error messages or logs (if available)",
                        "Screenshots (if applicable)",
                    ],
                },
            ],
            "estimated_time": "5-10 minutes",
        },
    }

    def generate_checklist(
        self, use_case: str, format_type: str = "text"
    ) -> str | dict[str, Any]:
        """Generate a checklist for a specific use case.

        Args:
            use_case: Use case key (e.g., "individual_membership", "application_creation")
            format_type: Output format ("text", "json", "markdown", "html")

        Returns:
            Formatted checklist string or dict
        """
        if use_case not in self.CHECKLISTS:
            logger.warning("Unknown use case: %s", use_case)
            return f"Checklist not found for use case: {use_case}"

        checklist = self.CHECKLISTS[use_case]

        if format_type == "json":
            import json

            return json.dumps(checklist, indent=2)
        elif format_type == "markdown":
            return self._format_markdown(checklist)
        elif format_type == "html":
            return self._format_html(checklist)
        else:  # text
            return self._format_text(checklist)

    def _format_text(self, checklist: dict[str, Any]) -> str:
        """Format checklist as plain text."""
        lines = []
        lines.append(f"\n{'=' * 60}")
        lines.append(f"{checklist['title']}")
        lines.append(f"{'=' * 60}")
        lines.append(f"\n{checklist['description']}")
        lines.append(f"\nEstimated Time: {checklist['estimated_time']}\n")

        for section in checklist["items"]:
            lines.append(f"\n[{section['category']}]")
            for i, item in enumerate(section["items"], 1):
                lines.append(f"  {i}. [ ] {item}")

        lines.append(f"\n{'=' * 60}\n")
        return "\n".join(lines)

    def _format_markdown(self, checklist: dict[str, Any]) -> str:
        """Format checklist as Markdown."""
        lines = []
        lines.append(f"# {checklist['title']}\n")
        lines.append(f"{checklist['description']}\n")
        lines.append(f"**Estimated Time:** {checklist['estimated_time']}\n")

        for section in checklist["items"]:
            lines.append(f"## {section['category']}\n")
            for item in section["items"]:
                lines.append(f"- [ ] {item}")
            lines.append("")

        return "\n".join(lines)

    def _format_html(self, checklist: dict[str, Any]) -> str:
        """Format checklist as HTML."""
        html = []
        html.append("<html><body>")
        html.append(f"<h1>{checklist['title']}</h1>")
        html.append(f"<p>{checklist['description']}</p>")
        html.append(f"<p><strong>Estimated Time:</strong> {checklist['estimated_time']}</p>")

        for section in checklist["items"]:
            html.append(f"<h2>{section['category']}</h2>")
            html.append("<ul>")
            for item in section["items"]:
                html.append(f"<li><input type='checkbox'> {item}</li>")
            html.append("</ul>")

        html.append("</body></html>")
        return "\n".join(html)

    def list_available_checklists(self) -> list[str]:
        """List all available checklists.

        Returns:
            List of available use case keys
        """
        return list(self.CHECKLISTS.keys())

    def get_checklist_metadata(self) -> dict[str, dict[str, Any]]:
        """Get metadata for all checklists.

        Returns:
            Dict mapping use case to title and description
        """
        metadata: dict[str, dict[str, Any]] = {}
        for key, checklist in self.CHECKLISTS.items():
            metadata[key] = {
                "title": checklist["title"],
                "description": checklist["description"],
            }
        return metadata
