from core.secrets import load_secrets_from_keyvault


def test_load_secrets_fallback_env(tmp_path, monkeypatch):
    # Ensure when AZURE_KEY_VAULT_URI is not set, it picks from environment
    monkeypatch.delenv("AZURE_KEY_VAULT_URI", raising=False)
    monkeypatch.setenv("AZURE_CLIENT_ID", "env-client-id")
    res = load_secrets_from_keyvault()
    assert isinstance(res, dict)
    assert res.get("AZURE_CLIENT_ID") == "env-client-id"
