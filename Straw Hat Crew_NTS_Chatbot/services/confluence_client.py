"""Confluence REST client with robust search and snippet extraction.

This client uses a personal access token and the Confluence REST API. It provides
search and page content retrieval, with safe fallbacks to avoid hallucination.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Dict, List

import requests

logger = logging.getLogger("agent_platform.confluence_client")


class ConfluenceClient:
    def __init__(
        self,
        base_url: str | None = None,
        api_token: str | None = None,
        user: str | None = None,
    ):
        self.base_url = base_url or os.getenv("CONFLUENCE_BASE_URL")
        self.api_token = api_token or os.getenv("CONFLUENCE_API_TOKEN")
        self.user = user or os.getenv("CONFLUENCE_USER")
        self.available = bool(self.base_url and self.api_token and self.user)
        logger.debug("ConfluenceClient available=%s", self.available)

    def search(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        if not self.available:
            logger.debug("Confluence not configured, returning empty list")
            return []
        try:
            url = f"{self.base_url}/rest/api/content/search"
            params = {"cql": f'text ~ "{query}"', "limit": str(limit)}
            # ensure non-None auth values for mypy
            assert isinstance(self.user, str) and isinstance(self.api_token, str)
            resp = requests.get(
                url, params=params, auth=(self.user, self.api_token), timeout=10
            )
            resp.raise_for_status()
            data = resp.json()
            results = []
            for r in data.get("results", [])[:limit]:
                results.append(
                    {
                        "title": r.get("title"),
                        "id": r.get("id"),
                        "url": f"{self.base_url}/pages/{r.get('id')}",
                        "excerpt": r.get("excerpt", ""),
                    }
                )
            return results
        except Exception:
            logger.exception("Confluence search failed")
            return []

    def fetch_page(self, page_id: str) -> str:
        if not self.available:
            return ""
        try:
            url = f"{self.base_url}/rest/api/content/{page_id}?expand=body.storage"
            assert isinstance(self.user, str) and isinstance(self.api_token, str)
            resp = requests.get(url, auth=(self.user, self.api_token), timeout=10)
            resp.raise_for_status()
            data = resp.json()
            return data.get("body", {}).get("storage", {}).get("value", "")
        except Exception:
            logger.exception("Failed to fetch page %s", page_id)
            return ""

    def extract_snippets(self, pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        snippets = []
        for p in pages:
            page_id = p.get("id")
            content = self.fetch_page(str(page_id)) if page_id else ""
            snippet = content[:500] if content else p.get("excerpt", "")
            snippets.append(
                {"title": p.get("title"), "snippet": snippet, "url": p.get("url")}
            )
        return snippets
