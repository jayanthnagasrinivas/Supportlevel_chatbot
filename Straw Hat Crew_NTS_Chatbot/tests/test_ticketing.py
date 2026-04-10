from core.audit import Auditor
from services.ticketing_service import TicketingService


def test_ticket_preview_and_create(tmp_path):
    audit_file = tmp_path / "audit.log"
    auditor = Auditor(path=str(audit_file))
    t = TicketingService(dry_run=True, auditor=auditor)

    payload = {
        "summary": "Test",
        "description": "desc",
        "issue_type": "Bug",
        "priority": "P3",
        "team": "Eng",
    }
    preview = t.preview_ticket(payload=payload, system="jira")
    assert preview["preview"] is True

    created = t.create_ticket(payload=payload, system="jira")
    assert created["status"] == "dry_run"

    # audit file should contain lines
    lines = audit_file.read_text().splitlines()
    assert any(
        "ticket_created_dry" in line or "ticket_previewed" in line for line in lines
    )
