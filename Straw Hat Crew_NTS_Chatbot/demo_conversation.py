"""Scripted demo showcasing the platform capabilities."""

from __future__ import annotations

import time

from agents.supervisor_agent import SupervisorAgent


def run_demo(supervisor: SupervisorAgent):
    print("\n--- Demo: Self-clarification loop (low confidence) ---")
    session = "demo-clarify-1"
    q = "I have a problem"
    print("USER:", q)
    res = supervisor.handle_message(session_id=session, message=q)
    print("AGENT:", res["answer"])
    if res.get("explain"):
        print("EXPLAIN:", res.get("explain"))
    print()

    print("\n--- Demo: Support flow (multi-agent silent debate) ---")
    session = "demo-support-2"
    msgs = [
        "I need help creating an application",
        "MyEnterpriseApp",
        "Short app to manage accounts",
        "Private",
        "owner@example.com",
    ]
    for m in msgs:
        print("USER:", m)
        res = supervisor.handle_message(session_id=session, message=m)
        print("AGENT:", res["answer"])
        if res.get("explain"):
            print("EXPLAIN:", res.get("explain"))
        print()
        time.sleep(0.4)

    # Now user asks to 'create' and support suggests, triage validates risk
    print("USER: Please create the app")
    res = supervisor.handle_message(session_id=session, message="Please create the app")
    print("AGENT:", res["answer"])
    if res.get("explain"):
        print("EXPLAIN:", res.get("explain"))
    print()

    print("\n--- Demo: Issue triage with auto-resolution and preview ---")
    session = "demo-triage-2"
    issue = "Users are seeing access denied when attempting to log into the portal."
    print("USER:", issue)
    res = supervisor.handle_message(session_id=session, message=issue)
    print("AGENT:", res["answer"])
    if res.get("explain"):
        print("EXPLAIN:", res.get("explain"))
    print()

    details = res.get("details", {})
    preview = details.get("ticket_preview")
    if preview:
        print("AGENT: Ticket preview:", preview)
        print("USER: yes, create ticket")
        payload = preview["payload"]
        system = preview["system"]
        ticket_resp = supervisor.ticketing_service.create_ticket(
            payload=payload, system=system
        )
        print("AGENT: Created ticket (simulated):", ticket_resp)

    print("\n--- Demo: Feedback loop and executive summary ---")
    # Simulate feedback
    support = supervisor.support_agent
    # use the demo triage session id to record feedback
    support.record_feedback(session, "triage_flow", helpful=False, note="not resolved")
    print("AGENT: Recorded feedback. Stats:", supervisor.feedback_service.get_stats())

    # Executive summary
    print("AGENT Executive Summary:\n", support.executive_summary(session))

    print("\nDemo complete.")
