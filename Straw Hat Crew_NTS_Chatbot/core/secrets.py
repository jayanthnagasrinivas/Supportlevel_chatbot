"""Secure secrets loader with Azure Key Vault support.

This helper attempts to read required secrets from Azure Key Vault when `AZURE_KEY_VAULT_URI`
is provided. It uses `DefaultAzureCredential` for secure authentication (managed identity,
service principal, or developer auth). If Key Vault or the SDK is unavailable, it falls
back to reading secrets from environment variables.

Security notes:
- Do NOT log secret values.
- In CI, use `azure/login` with a service principal and `az keyvault secret show` or the
  Key Vault client to fetch secrets securely.
"""

from __future__ import annotations

import logging
import os
from typing import Any, Dict

logger = logging.getLogger("agent_platform.secrets")

# typing-friendly optional imports
DefaultAzureCredential: Any = None
SecretClient: Any = None
try:
    from azure.identity import DefaultAzureCredential as _DefaultAzureCredential
    from azure.keyvault.secrets import SecretClient as _SecretClient

    DefaultAzureCredential = _DefaultAzureCredential
    SecretClient = _SecretClient
except Exception:  # pragma: no cover - optional dependency
    DefaultAzureCredential = None
    SecretClient = None

DEFAULT_SECRET_NAMES = [
    "AZURE_TENANT_ID",
    "AZURE_CLIENT_ID",
    "AZURE_CLIENT_SECRET",
    "AZURE_PROJECT_ENDPOINT",
    "CONFLUENCE_API_TOKEN",
    "CONFLUENCE_USER",
    "JIRA_API_TOKEN",
    "JIRA_USER",
    "SNOW_API_TOKEN",
    "SNOW_USER",
]


def load_secrets_from_keyvault(
    vault_uri: str | None = None, secret_names: list | None = None
) -> Dict[str, str]:
    """Load secrets from Azure Key Vault and set them in the environment.

    - `vault_uri`: full vault URI (e.g., https://myvault.vault.azure.net/), falls back to env AZURE_KEY_VAULT_URI
    - `secret_names`: list of secret names to fetch; falls back to DEFAULT_SECRET_NAMES

    Returns a dict of secrets found. Does not include secrets that failed to fetch.
    """
    vault_uri = vault_uri or os.getenv("AZURE_KEY_VAULT_URI")
    if secret_names:
        secret_names = secret_names
    else:
        env_names = os.getenv("KEYVAULT_SECRET_NAMES")
        if env_names:
            secret_names = [s.strip() for s in env_names.split(",")]
        else:
            secret_names = DEFAULT_SECRET_NAMES
    secrets: Dict[str, str] = {}

    if not vault_uri:
        logger.debug(
            "No AZURE_KEY_VAULT_URI configured; falling back to environment variables"
        )
        # copy from env where present
        for name in secret_names:
            val = os.getenv(name)
            if val:
                secrets[name] = val
        return secrets

    if not (DefaultAzureCredential and SecretClient):
        logger.warning(
            "Azure Key Vault SDK not installed; falling back to environment variables"
        )
        for name in secret_names:
            val = os.getenv(name)
            if val:
                secrets[name] = val
        return secrets

    try:
        cred = DefaultAzureCredential()
        client = SecretClient(vault_url=vault_uri, credential=cred)
        for name in secret_names:
            try:
                sec = client.get_secret(name)
                if sec and getattr(sec, "value", None):
                    secrets[name] = sec.value
                    # set in environment for the running process, avoid printing
                    os.environ[name] = sec.value
            except Exception:
                logger.debug("Secret %s not found in Key Vault or access denied", name)
        return secrets
    except Exception as exc:  # pragma: no cover - runtime issues
        logger.exception("Key Vault access failed:%s", exc)
        # fallback
        for name in secret_names:
            val = os.getenv(name)
            if val:
                secrets[name] = val
        return secrets
