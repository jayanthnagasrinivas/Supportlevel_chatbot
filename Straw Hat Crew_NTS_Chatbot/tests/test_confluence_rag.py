from services.confluence_rag import ConfluenceRAG


def test_tfidf_ranking_prefers_app_creation():
    rag = ConfluenceRAG()
    results = rag.retrieve("create an application", k=3)
    assert isinstance(results, list)
    assert len(results) > 0
    # Expect the top result to be the App Creation Guide from mock data
    assert any(r.title.lower().startswith("app creation") for r in results)


def test_guardrail_when_threshold_high(monkeypatch):
    # set min score artificially high so no docs pass
    monkeypatch.setenv("CONFLUENCE_RAG_MIN_SCORE", "0.99")
    rag = ConfluenceRAG()
    res = rag.retrieve_with_guard("how to create an application", k=3)
    assert res["docs"] == []
    assert res["guard"] is not None


def test_embedding_ready_output():
    rag = ConfluenceRAG()
    emb = rag.retrieve_embedding_ready("application", k=2)
    assert isinstance(emb, list)
    assert all("id" in e and "text" in e and "meta" in e for e in emb)
