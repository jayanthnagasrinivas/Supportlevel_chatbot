"""Role-Based Access Control (RBAC) for the agent platform.

Controls access to features and information based on user role:
- End users: Public documentation, application flows
- Business users: Internal docs, policy details, analytics
- Admins: Everything including audit logs and user management
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger("agent_platform.rbac")


class RBACManager:
    """Manages role-based access control."""

    def __init__(self):
        self.role_permissions = {
            "end_user": {
                "access_documentation": True,
                "access_internal_docs": False,
                "access_audit_logs": False,
                "create_tickets": True,
                "view_own_tickets": True,
                "view_all_tickets": False,
                "manage_users": False,
                "view_analytics": False,
                "access_admin_panel": False,
                "export_data": False,
            },
            "business_user": {
                "access_documentation": True,
                "access_internal_docs": True,
                "access_audit_logs": False,
                "create_tickets": True,
                "view_own_tickets": True,
                "view_all_tickets": True,
                "manage_users": False,
                "view_analytics": True,
                "access_admin_panel": False,
                "export_data": True,
            },
            "admin": {
                "access_documentation": True,
                "access_internal_docs": True,
                "access_audit_logs": True,
                "create_tickets": True,
                "view_own_tickets": True,
                "view_all_tickets": True,
                "manage_users": True,
                "view_analytics": True,
                "access_admin_panel": True,
                "export_data": True,
            },
        }

    def check_permission(self, role: str, permission: str) -> bool:
        """Check if a role has a specific permission.

        Args:
            role: User role ("end_user", "business_user", "admin")
            permission: Permission to check

        Returns:
            True if allowed, False otherwise
        """
        perms = self.role_permissions.get(role, {})
        allowed = perms.get(permission, False)
        if not allowed:
            logger.warning(
                "Access denied for role=%s permission=%s", role, permission
            )
        return allowed

    def filter_content_by_role(
        self, content: dict[str, Any], role: str
    ) -> dict[str, Any]:
        """Filter content based on role permissions.

        Removes/masks sensitive fields for lower-privilege roles.

        Args:
            content: Content dict to filter
            role: User role

        Returns:
            Filtered content dict
        """
        filtered = content.copy()

        # Remove internal fields for end users
        if role == "end_user":
            internal_fields = [
                "internal_notes",
                "audit_trail",
                "owner_team",
                "sla_metrics",
            ]
            for field in internal_fields:
                filtered.pop(field, None)

        return filtered

    def get_role_capabilities(self, role: str) -> list[str]:
        """Get list of capabilities for a role.

        Args:
            role: User role

        Returns:
            List of capability names
        """
        perms = self.role_permissions.get(role, {})
        return [k for k, v in perms.items() if v]
