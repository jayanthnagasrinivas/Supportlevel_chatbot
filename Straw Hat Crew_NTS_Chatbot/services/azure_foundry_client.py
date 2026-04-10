"""Azure AI Foundry client wrapper with secure auth and fallback mock behavior.

This wrapper uses ClientSecretCredential to fetch an access token and calls the
Azure AI Foundry REST endpoint if the official SDK is not available. For production,
replace/use the official Azure SDK calls.
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass

import requests
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

try:
    from azure.identity import ClientSecretCredential
except Exception:  # pragma: no cover - optional dependency
    ClientSecretCredential = None

logger = logging.getLogger("agent_platform.azure_foundry")

# Basic prompt templates
_PROMPTS = {
    "summarize": "Summarize the following in 3 concise bullets, preserving important facts and citing sources when provided:\n\n{content}",
    "clarify": "You are a helpful assistant. Ask one concise clarifying question to resolve ambiguity: {content}",
    "explain": "Given the user question: {question}\nAnd the proposed action: {action}\nExplain in 2-3 lines why this action is appropriate, and list any assumptions or risks.",
}


@dataclass
class AzureFoundryClient:
    project_endpoint: str | None = None
    tenant_id: str | None = None
    client_id: str | None = None
    client_secret: str | None = None
    model: str | None = None

    def __post_init__(self):
        self.project_endpoint = self.project_endpoint or os.getenv(
            "AZURE_PROJECT_ENDPOINT"
        )
        self.tenant_id = self.tenant_id or os.getenv("AZURE_TENANT_ID")
        self.client_id = self.client_id or os.getenv("AZURE_CLIENT_ID")
        self.client_secret = self.client_secret or os.getenv("AZURE_CLIENT_SECRET")
        self.model = self.model or os.getenv("AZURE_FOUNDRY_MODEL", "gpt-4o-mini")
        self.available = bool(
            self.project_endpoint
            and self.tenant_id
            and self.client_id
            and self.client_secret
            and ClientSecretCredential
        )
        logger.debug(
            "AzureFoundryClient available=%s model=%s", self.available, self.model
        )
        if self.available:
            self.credential = ClientSecretCredential(
                tenant_id=self.tenant_id,
                client_id=self.client_id,
                client_secret=self.client_secret,
            )

    def _get_token(self) -> str | None:
        if not self.available:
            return None
        try:
            token = self.credential.get_token(
                "https://cognitiveservices.azure.com/.default"
            )
            return token.token
        except Exception:
            logger.exception("Failed to obtain Azure token")
            return None

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type(Exception),
    )
    def _call_project(self, prompt: str, temperature: float = 0.2) -> str:
        """Call the Foundry project REST endpoint with retry/backoff."""
        token = self._get_token()
        if not token:
            raise RuntimeError(
                "Azure authentication failed or ClientSecretCredential not available"
            )
        url = f"{self.project_endpoint}/invoke"
        payload = {"model": self.model, "input": prompt, "temperature": temperature}
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        # support structured responses: allow model to return JSON in 'result' or 'output'
        raw = data.get("result") or data.get("output") or ""
        if isinstance(raw, (str,)):
            # try to parse JSON if model returned JSON text
            try:
                return json.loads(raw)
            except Exception:
                return raw
        return raw

    def summarize_text(self, text: str) -> str:
        """Summarize text using the model; fallback to heuristic when unavailable."""
        if self.available:
            prompt = _PROMPTS["summarize"].format(content=text)
            try:
                out = self._call_project(prompt)
                if isinstance(out, str):
                    return out
                # if model returned structured content
                if isinstance(out, list):
                    return "\n".join(["- " + s for s in out])
                if isinstance(out, dict):
                    return out.get("summary", json.dumps(out))
            except Exception:
                logger.exception("Summarize call failed, falling back")
        # fallback naive summarization
        lines = text.strip().split(". ")
        bullets = lines[:3]
        return "\n".join(["- " + b.strip() for b in bullets if b])

    def clarify_question(self, text: str) -> str:
        """Generate a short clarifying question for low-confidence intents."""
        if self.available:
            prompt = _PROMPTS["clarify"].format(content=text)
            try:
                out = self._call_project(prompt)
                return out if isinstance(out, str) else str(out)
            except Exception:
                logger.exception("Clarify call failed, using fallback")
        # fallback
        return "To make sure I get this right, can you confirm whether you want help with application guidance, documentation, or are reporting an issue?"

    def explain_decision(self, question: str, action: str) -> str:
        """Ask the model to explain its recommendation (brief explainability panel)."""
        if self.available:
            prompt = _PROMPTS["explain"].format(question=question, action=action)
            try:
                out = self._call_project(prompt, temperature=0.0)
                return out if isinstance(out, str) else str(out)
            except Exception:
                logger.exception("Explain call failed, falling back")
        # fallback
        return f"Suggested action: {action}. This recommendation is based on heuristics and prior known patterns."
