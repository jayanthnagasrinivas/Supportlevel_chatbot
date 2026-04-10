"""Business User Documentation Agent.

Specialized agent for business users (ops/support/SME) with:
- Access to internal documentation
- Ability to compare documentation versions
- Analytics and insights
- User management capabilities
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("agent_platform.business_docs_agent")


class BusinessDocsAgent:
    """Handles documentation requests for business users."""

    def __init__(self, rag_service: Any = None, rbac: Any = None):
        self.rag_service = rag_service
        self.rbac = rbac

    def retrieve_with_internal_access(
        self, query: str, user_role: str = "business_user", k: int = 5
    ) -> dict[str, Any]:
        """Retrieve documentation with access to internal docs.

        Args:
            query: Search query
            user_role: User's role for access control
            k: Number of results

        Returns:
            Dict with docs, internal_docs, and explanation
        """
        result: dict[str, Any] = {}

        # Regular documentation
        if self.rag_service:
            regular_docs = self.rag_service.retrieve_with_guard(query, k=k)
            result["docs"] = regular_docs.get("docs", [])
        else:
            result["docs"] = []

        # Internal documentation (business users only)
        if user_role == "business_user" and self.rbac:
            if self.rbac.check_permission(user_role, "access_internal_docs"):
                internal_docs = self._retrieve_internal_docs(query, k=k // 2)
                result["internal_docs"] = internal_docs
                logger.info("Provided internal docs to business user")
        elif user_role == "admin":
            internal_docs = self._retrieve_internal_docs(query, k=k)
            result["internal_docs"] = internal_docs

        return result

    def _retrieve_internal_docs(self, query: str, k: int = 3) -> list[dict[str, Any]]:
        """Retrieve internal documentation.

        Args:
            query: Search query
            k: Number of results

        Returns:
            List of internal doc snippets
        """
        internal_docs = [
            {
                "title": "[INTERNAL] Support Escalation Procedures",
                "section": "How to escalate complex issues",
                "content": "For issues requiring manual intervention: 1. Create JIRA ticket, 2. Tag on-call engineer, 3. Set priority based on SLA",
                "url": "https://confluence.example/internal/escalation",
                "access_level": "business_user",
            },
            {
                "title": "[INTERNAL] User Management Guidelines",
                "section": "Adding/removing users",
                "content": "Use IAM panel to add users. Follow approval workflow. Audit all changes.",
                "url": "https://confluence.example/internal/users",
                "access_level": "business_user",
            },
            {
                "title": "[INTERNAL] Analytics Dashboard Guide",
                "section": "Understanding metrics",
                "content": "Dashboard shows user adoption, ticket metrics, platform health. Update weekly for stakeholder reports.",
                "url": "https://confluence.example/internal/analytics",
                "access_level": "business_user",
            },
        ]

        # Filter by query (simplified)
        query_l = query.lower()
        filtered = [
            d
            for d in internal_docs
            if query_l in d["title"].lower()
            or query_l in d["content"].lower()
        ]

        return filtered[:k] if filtered else internal_docs[:k]

    def compare_documentation_versions(
        self, doc_id: str, version1: str, version2: str
    ) -> dict[str, Any]:
        """Compare two versions of documentation.

        Args:
            doc_id: Document identifier
            version1: First version (e.g., "v2.0")
            version2: Second version (e.g., "v2.1")

        Returns:
            Dict with comparison and highlights
        """
        # In production, this would fetch actual doc versions
        # For demo, return mock comparison
        return {
            "document": doc_id,
            "version1": version1,
            "version2": version2,
            "changes": [
                {
                    "section": "Authorization Requirements",
                    "type": "updated",
                    "details": "Added multi-factor authentication requirement",
                },
                {
                    "section": "Approval Timeline",
                    "type": "changed",
                    "details": "Reduced from 5 days to 3 days",
                },
                {
                    "section": "Additional Checklist Item",
                    "type": "added",
                    "details": "Compliance audit required for corporate tier",
                },
            ],
            "summary": "3 changes detected between versions",
        }

    def get_business_metrics(self) -> dict[str, Any]:
        """Get business metrics and KPIs.

        Returns:
            Dict with key metrics
        """
        return {
            "platform_health": {
                "uptime": "99.98%",
                "avg_response_time": "245ms",
                "active_users": 1250,
            },
            "tickets": {
                "open": 42,
                "avg_resolution_time": "4.2 hours",
                "satisfaction": "4.7/5.0",
            },
            "users": {
                "total": 3500,
                "new_this_week": 125,
                "churn_rate": "0.3%",
            },
        }

    def generate_team_report(self, team_name: str) -> str:
        """Generate a report for a team.

        Args:
            team_name: Team name

        Returns:
            Formatted report
        """
        report = []
        report.append(f"\n{'=' * 60}")
        report.append(f"Team Report: {team_name}")
        report.append(f"{'=' * 60}\n")

        metrics = self.get_business_metrics()

        report.append("Platform Health:")
        for key, value in metrics["platform_health"].items():
            report.append(f"  {key}: {value}")

        report.append("\nTicket Metrics:")
        for key, value in metrics["tickets"].items():
            report.append(f"  {key}: {value}")

        report.append("\nUser Metrics:")
        for key, value in metrics["users"].items():
            report.append(f"  {key}: {value}")

        report.append(f"\n{'=' * 60}\n")
        return "\n".join(report)
