"""A production-ready RAG (Retrieval Augmented Generation) wrapper for Confluence documentation.

This module provides:
- Retrieval with TF-IDF re-ranking (scikit-learn) when available
- Snippet extraction and embedding-ready outputs
- Hallucination guardrails (configurable min score)
- Safe fallbacks to a mock dataset when Confluence or sklearn is unavailable
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from typing import Any, Dict, List, cast

logger = logging.getLogger("agent_platform.confluence")

# Optional heavy deps
TfidfVectorizer: Any = None
cosine_similarity: Any = None
try:
    from sklearn.feature_extraction.text import TfidfVectorizer as _TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity as _cosine_similarity

    TfidfVectorizer = _TfidfVectorizer
    cosine_similarity = _cosine_similarity
except Exception:  # pragma: no cover - optional dependency
    TfidfVectorizer = None
    cosine_similarity = None

# Simple HTTP client is optional; use backoff in production
requests: Any = None
try:
    import requests  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    requests = None


@dataclass
class DocSnippet:
    title: str
    snippet: str
    url: str
    score: float


class ConfluenceRAG:
    def __init__(self, base_url: str | None = None, api_token: str | None = None):
        self.base_url = base_url or os.getenv("CONFLUENCE_BASE_URL")
        self.api_token = api_token or os.getenv("CONFLUENCE_API_TOKEN")
        self.available = bool(self.base_url and self.api_token and requests)
        self._min_score = float(os.getenv("CONFLUENCE_RAG_MIN_SCORE", 0.15))
        logger.debug(
            "ConfluenceRAG available=%s min_score=%s", self.available, self._min_score
        )

        # Mock dataset for demo
        self._mock_docs = [
            {
                "title": "Onboarding Policy",
                "content": "All employees must complete onboarding within 30 days. KYC and training are required.",
                "url": "https://confluence.example/board/1",
            },
            {
                "title": "App Creation Guide",
                "content": "To create an application, first register in the console and choose a unique name. Then request access from the IAM team.",
                "url": "https://confluence.example/board/2",
            },
            {
                "title": "Incident Response",
                "content": "If you see a P1, follow these steps: notify on-call, record impact, and start mitigation.",
                "url": "https://confluence.example/board/3",
            },
        ]

        # In-memory index for TF-IDF
        self._corpus_texts: List[str] = []
        self._corpus_meta: List[Dict[str, Any]] = []
        self._vectorizer = (
            TfidfVectorizer(stop_words="english") if TfidfVectorizer else None
        )
        # Pre-build index from mock docs for offline usage
        self._build_index_from_docs(self._mock_docs)

    def _build_index_from_docs(self, docs: List[Dict[str, str]]):
        self._corpus_texts = [d.get("content", "") for d in docs]
        self._corpus_meta = docs.copy()
        if self._vectorizer and self._corpus_texts:
            try:
                self._tfidf = self._vectorizer.fit_transform(self._corpus_texts)
            except Exception:
                logger.exception("TF-IDF fit failed; disabling vectorizer")
                self._vectorizer = None
                self._tfidf = None
        else:
            self._tfidf = None

    def _fetch_remote_pages(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Fetch candidate pages from Confluence; returns pages with 'title', 'id', 'url', 'excerpt'."""
        if not self.available:
            return []
        try:
            search_url = f"{self.base_url}/rest/api/content/search"
            params = {"cql": f'text ~ "{query}"', "limit": str(limit)}
            headers = {"Accept": "application/json"}
            # Narrow types for mypy: ensure auth and params types are acceptable
            auth = ("", self.api_token or "")
            resp = requests.get(
                search_url,
                params=cast(Any, params),
                headers=headers,
                auth=cast(Any, auth),
                timeout=8,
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
        except Exception as exc:
            logger.exception("Confluence remote fetch failed: %s", exc)
            return []

    def _score_candidates(
        self, query: str, candidates: List[Dict[str, Any]]
    ) -> List[DocSnippet]:
        """Re-rank candidate pages using TF-IDF cosine similarity when available."""
        if not candidates:
            return []
        texts = [c.get("excerpt") or c.get("snippet") or "" for c in candidates]
        if self._vectorizer and self._tfidf is not None:
            # combine corpus from remote candidates and local index
            try:
                q_vec = self._vectorizer.transform([query])
                # build vectors for candidate texts
                cand_vec = self._vectorizer.transform(texts)
                sims = cosine_similarity(q_vec, cand_vec).flatten()
                scored = []
                for c, s in zip(candidates, sims):
                    scored.append(
                        DocSnippet(
                            title=c.get("title", "Untitled"),
                            snippet=(c.get("excerpt") or c.get("snippet") or "")[:1000],
                            url=c.get("url", ""),
                            score=float(s),
                        )
                    )
                scored.sort(key=lambda d: d.score, reverse=True)
                return scored
            except Exception:
                logger.exception(
                    "TF-IDF scoring failed; falling back to substring scores"
                )
        # Fallback scoring: simple substring heuristics
        q = query.lower()
        scored = []
        for c in candidates:
            s = (
                1.0
                if q in (c.get("excerpt", "") or c.get("title", "")).lower()
                else 0.2
            )
            scored.append(
                DocSnippet(
                    title=c.get("title", "Untitled"),
                    snippet=(c.get("excerpt") or "")[:1000],
                    url=c.get("url", ""),
                    score=float(s),
                )
            )
        scored.sort(key=lambda d: d.score, reverse=True)
        return scored

    def retrieve(self, query: str, k: int = 3) -> List[DocSnippet]:
        """Retrieve and re-rank top-k documents for the query.

        Returns a list of `DocSnippet` objects sorted by decreasing relevance score.
        """
        logger.info("RAG retrieve query=%s", query)
        # If remote Confluence available, fetch candidates; otherwise use mock docs as candidates
        candidates = []
        if self.available:
            pages = self._fetch_remote_pages(query, limit=20)
            # extract snippets (excerpt or fetch page) - simplified
            for p in pages:
                candidates.append(
                    {
                        "title": p.get("title"),
                        "excerpt": p.get("excerpt", ""),
                        "url": p.get("url"),
                    }
                )
        else:
            for d in self._mock_docs:
                candidates.append(
                    {
                        "title": d.get("title"),
                        "excerpt": d.get("content", ""),
                        "url": d.get("url"),
                    }
                )

        scored = self._score_candidates(query, candidates)
        # guardrail: if top score below threshold, return empty to let caller show hallucination guard
        if not scored or (scored and scored[0].score < self._min_score):
            logger.info(
                "Top doc score below min threshold (%.3f); returning no docs",
                self._min_score,
            )
            return []
        return scored[:k]

    def retrieve_embedding_ready(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Return documents as simple dicts suitable for embedding indexing.

        Example output:
            [{"id": "url_or_id", "text": "full snippet text", "meta": {"title": ..., "url": ...}}, ...]
        """
        docs = self.retrieve(query, k=k)
        out = []
        for d in docs:
            out.append(
                {
                    "id": d.url,
                    "text": d.snippet,
                    "meta": {"title": d.title, "url": d.url, "score": d.score},
                }
            )
        return out

    def summarize(self, docs: List[DocSnippet]) -> str:
        """Concatenate snippets with citations (LLM summarization can be applied upstream)."""
        if not docs:
            return "No relevant documentation found."
        lines = [f"{d.title} (source: {d.url}): {d.snippet}" for d in docs]
        return "\n\n".join(lines[:5])

    def retrieve_with_guard(self, query: str, k: int = 3) -> dict:
        """Return docs and guardrail message if none exceed the min threshold.

        Returns: {"docs": List[DocSnippet], "guard": Optional[str]}
        """
        docs = self.retrieve(query, k=k)
        if not docs:
            guard = "I couldn't find an official document for this. I recommend raising a ticket so the team can investigate and confirm the policy/steps."
            return {"docs": [], "guard": guard}
        return {"docs": docs, "guard": None}
