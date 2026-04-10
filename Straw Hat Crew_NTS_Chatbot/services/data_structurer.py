"""Structured Data Collection and Output Formatting.

Converts conversational data into structured formats (JSON, YAML) for API consumption
and downstream processing.
"""

from __future__ import annotations

import json
import logging
from typing import Any

logger = logging.getLogger("agent_platform.data_structurer")

try:
    import yaml  # type: ignore
except Exception:
    yaml = None  # type: ignore


class DataStructurer:
    """Collects and structures conversation data into API-ready formats."""

    def __init__(self):
        self.collected_data: dict[str, Any] = {}

    def add_field(self, key: str, value: Any) -> None:
        """Add or update a data field.

        Args:
            key: Field name
            value: Field value
        """
        self.collected_data[key] = value

    def add_document(self, name: str, file_path: str | None = None) -> None:
        """Record a document for submission.

        Args:
            name: Document name
            file_path: Path to document
        """
        if "documents" not in self.collected_data:
            self.collected_data["documents"] = []

        self.collected_data["documents"].append(
            {"name": name, "path": file_path, "status": "pending"}
        )

    def to_json(self) -> str:
        """Export collected data as JSON.

        Returns:
            JSON string
        """
        return json.dumps(self.collected_data, indent=2)

    def to_yaml(self) -> str:
        """Export collected data as YAML.

        Returns:
            YAML string if pyyaml available, JSON otherwise
        """
        if not yaml:
            logger.warning("PyYAML not available; falling back to JSON")
            return self.to_json()

        return yaml.dump(self.collected_data, default_flow_style=False)

    def to_dict(self) -> dict[str, Any]:
        """Export collected data as dict.

        Returns:
            Dictionary representation
        """
        return self.collected_data.copy()

    def to_table(self) -> str:
        """Export collected data as formatted table.

        Returns:
            Table-formatted string
        """
        lines = []
        for key, value in self.collected_data.items():
            if isinstance(value, list):
                value_str = f"[{len(value)} items]"
            elif isinstance(value, dict):
                value_str = "{...}"
            else:
                value_str = str(value)[:50]

            lines.append(f"  {key:<30} {value_str}")

        return "Collected Data:\n" + "\n".join(lines)

    def validate_required_fields(
        self, required_fields: list[str]
    ) -> tuple[bool, list[str]]:
        """Validate that required fields are present.

        Args:
            required_fields: List of field names that must be present

        Returns:
            Tuple of (is_valid, missing_fields)
        """
        missing = [f for f in required_fields if f not in self.collected_data]
        return len(missing) == 0, missing

    def get_summary(self) -> str:
        """Get human-friendly summary of collected data.

        Returns:
            Summary string
        """
        lines = ["Application Data Summary:"]
        for key, value in self.collected_data.items():
            if isinstance(value, list) and value:
                lines.append(f"• {key}: {len(value)} item(s)")
            elif isinstance(value, dict) and value:
                lines.append(f"• {key}: {len(value)} field(s)")
            elif value:
                lines.append(f"• {key}: {value}")

        return "\n".join(lines)
