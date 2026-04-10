from services.azure_foundry_client import AzureFoundryClient


def test_summarize_fallback():
    client = AzureFoundryClient(project_endpoint=None)
    text = "This is a sentence. This is another sentence. And another."
    s = client.summarize_text(text)
    assert isinstance(s, str)
    assert "- " in s or len(s) > 0


def test_clarify_fallback():
    client = AzureFoundryClient(project_endpoint=None)
    q = client.clarify_question("I have an issue")
    assert isinstance(q, str)
    assert "confirm" in q.lower() or "clarify" in q.lower()


def test_explain_fallback():
    client = AzureFoundryClient(project_endpoint=None)
    e = client.explain_decision("Users can't login", "Reset access")
    assert isinstance(e, str)
    assert "Suggested action" in e
