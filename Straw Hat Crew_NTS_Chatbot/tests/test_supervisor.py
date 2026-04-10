def test_self_clarify_low_confidence(supervisor):
    # 'I have a problem' yields low-confidence/unknown from simple intent detector
    # and should call the Azure clarifier when available; we simulate azure by attaching a mock
    class FakeAzure:
        available = True

        def clarify_question(self, text):
            return "To make sure I get this right, did you mean an access issue or a performance issue?"

    supervisor.azure_foundry = FakeAzure()

    res = supervisor.handle_message(session_id="s1", message="I have a problem")
    assert res["intent"] == "clarify"
    assert (
        "access issue" in res["answer"].lower()
        or "performance issue" in res["answer"].lower()
    )


def test_documentation_guardrail(monkeypatch, supervisor):
    # Simulate no docs found
    def fake_retrieve_with_guard(query, k=3):
        return {
            "docs": [],
            "guard": "I couldn't find an official document for this. I recommend raising a ticket.",
        }

    monkeypatch.setattr(
        supervisor.rag_service, "retrieve_with_guard", fake_retrieve_with_guard
    )
    res = supervisor.handle_message(session_id="s2", message="How do I onboard users?")
    assert res["intent"] == "documentation"
    assert (
        "couldn't find" in res["answer"].lower()
        or "recommend raising" in res["answer"].lower()
    )
    assert res.get("explain") and res["explain"]["confidence"] < 0.5


def test_issue_triage_and_preview(monkeypatch, supervisor):
    # Simulate triage returning payload
    def fake_analyze(text):
        return {
            "issue_type": "Access",
            "priority": "P2",
            "team": "Identity Team",
            "confidence": 0.85,
            "ticket_payload": {
                "summary": "Access denied",
                "description": text,
                "issue_type": "Access",
                "priority": "P2",
                "team": "Identity Team",
            },
            "ticket_system": "snow",
        }

    monkeypatch.setattr(supervisor.triage_agent, "analyze_issue", fake_analyze)
    res = supervisor.handle_message(
        session_id="s3", message="Users can't log in, access denied"
    )
    assert res["intent"] == "issue_report"
    details = res["details"]
    assert "triage" in details and details["triage"]["ticket_payload"][
        "summary"
    ].lower().startswith("access")
    assert "ticket_preview" in details


def test_support_auto_suggest(monkeypatch, supervisor):
    # Support suggests with high confidence and triage returns low risk
    def fake_suggest(session_id, message):
        return {
            "suggestion": "Create the app as requested",
            "confidence": 0.95,
            "source": "progressive_form_state",
        }

    def fake_eval(suggestion):
        return {"risk_score": 0.1, "explanation": "low risk"}

    monkeypatch.setattr(supervisor.support_agent, "suggest_solution", fake_suggest)
    monkeypatch.setattr(supervisor.triage_agent, "evaluate_solution", fake_eval)

    res = supervisor.handle_message(session_id="s4", message="Please create the app")
    assert res["intent"] == "support"
    assert res["confidence"] >= 0.9
    assert (
        "Suggested action" in res["answer"]
        or "suggested action" in res["answer"].lower()
    )
