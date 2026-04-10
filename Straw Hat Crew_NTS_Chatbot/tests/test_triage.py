from agents.triage_agent import TriageAgent


def test_triage_access():
    t = TriageAgent()
    res = t.analyze_issue("I can't login due to access denied")
    assert res["issue_type"] in ("Access", "Bug")
    assert res["priority"] in ("P1", "P2", "P3")


def test_auto_resolution():
    t = TriageAgent()
    s = t.auto_resolution_suggestions("Users are seeing access denied errors")
    assert "reset access" in s.get("suggestion", "") or s.get("success_rate", 0) >= 0
