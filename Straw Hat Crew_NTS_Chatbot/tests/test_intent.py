from core.intent_detection import detect_intent


def test_detect_support_intent():
    r = detect_intent("I need help creating an application")
    assert r.intent == "support"
    assert r.confidence > 0.4


def test_detect_issue_intent():
    r = detect_intent("The service is down and I get an error")
    assert r.intent == "issue_report"
    assert r.confidence > 0.4
