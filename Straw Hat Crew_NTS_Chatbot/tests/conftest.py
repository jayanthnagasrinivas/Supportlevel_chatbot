import pytest

from agents.supervisor_agent import SupervisorAgent
from agents.support_agent import SupportAgent
from agents.triage_agent import TriageAgent
from core.audit import Auditor
from core.config import load_config
from core.memory import Memory
from core.metrics import Telemetry
from services.confluence_rag import ConfluenceRAG
from services.feedback_service import FeedbackService
from services.ticketing_service import TicketingService


@pytest.fixture()
def supervisor():
    memory = Memory()
    rag = ConfluenceRAG()
    config = load_config()
    auditor = Auditor()
    telemetry = Telemetry()
    feedback = FeedbackService()
    ticketing = TicketingService(dry_run=True, auditor=auditor)
    support = SupportAgent(memory=memory, feedback_service=feedback)
    triage = TriageAgent()
    sup = SupervisorAgent(
        memory=memory,
        support_agent=support,
        triage_agent=triage,
        rag_service=rag,
        ticketing_service=ticketing,
        feedback_service=feedback,
        config=config,
        auditor=auditor,
        telemetry=telemetry,
    )
    return sup
