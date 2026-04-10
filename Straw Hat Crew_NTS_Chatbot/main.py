"""Entry point for the Agentic AI Support Platform demo.

This module wires the components together. Replace mock components with production
integrations when available.

New Enterprise Features:
- Persona detection (end_user, business_user, admin)
- RBAC (Role-Based Access Control)
- Analytics and conversation tracking
- Handoff detection and escalation
- Application guidance with step tracking
"""

from __future__ import annotations

import argparse
import logging
import os
from typing import Any, cast

from dotenv import load_dotenv

from agents.application_agent import ApplicationGuidanceAgent
from agents.business_docs_agent import BusinessDocsAgent
from agents.supervisor_agent import SupervisorAgent
from agents.support_agent import SupportAgent
from agents.triage_agent import TriageAgent
from core.analytics import AnalyticsEngine
from core.audit import Auditor
from core.config import load_config
from core.memory import Memory
from core.metrics import Telemetry
from core.rbac import RBACManager
from services.checklist_generator import ChecklistGenerator
from services.confluence_rag import ConfluenceRAG
from services.data_structurer import DataStructurer
from services.ticket_analyzer import TicketAnalyzer
from services.ticketing_service import TicketingService

logger = logging.getLogger("agent_platform")


def setup_logging():
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(
        level=getattr(logging, level),
        format="%(asctime)s %(name)s %(levelname)s: %(message)s",
    )


def build_platform() -> SupervisorAgent:
    from core.secrets import load_secrets_from_keyvault

    # Load secrets from Key Vault if configured (securely sets env vars for runtime)
    try:
        load_secrets_from_keyvault()
    except Exception:
        logger.exception(
            "Failed to load secrets from keyvault; continuing without them"
        )

    # Choose memory backend: Redis if REDIS_URL present, else in-memory
    memory: Any = None
    try:
        from core.memory_redis import RedisMemory

        redis_url = os.getenv("REDIS_URL")
        if redis_url:
            memory = RedisMemory(url=redis_url)
            if not memory.available:
                memory = Memory()
        else:
            memory = Memory()
    except Exception:
        memory = Memory()

    # Wire services with any secrets now available in env
    rag = ConfluenceRAG()
    config = load_config()
    auditor = Auditor()
    telemetry = Telemetry()

    # Initialize new enterprise features
    rbac = RBACManager()
    analytics = AnalyticsEngine()
    ticket_analyzer = TicketAnalyzer()
    checklist_generator = ChecklistGenerator()
    data_structurer = DataStructurer()
    app_guidance = ApplicationGuidanceAgent()
    business_docs = BusinessDocsAgent(rag_service=rag, rbac=rbac)

    # Feedback service: initialize robustly
    feedback: Any
    try:
        from services.feedback_service import FeedbackService as _FeedbackService

        feedback = _FeedbackService()
    except Exception:
        logger.exception("Failed to initialize FeedbackService, using fallback")

        class _FallbackFeedback:
            def record_feedback(self, *_, **__):
                return None

            def get_stats(self):
                return {}

        feedback = _FallbackFeedback()

    # Azure Foundry client uses AZURE_* env vars or Key Vault-populated env
    try:
        from services.azure_foundry_client import (
            AzureFoundryClient as _AzureFoundryClient,
        )

        af_client: Any = _AzureFoundryClient()
    except Exception:
        logger.exception("Failed to initialize AzureFoundryClient, using fallback")

        class _FallbackAzure:
            available = False

        af_client = _FallbackAzure()

    ticketing = TicketingService(dry_run=config.ticketing_dry_run, auditor=auditor)
    support = SupportAgent(memory=memory, feedback_service=feedback)
    triage = TriageAgent()

    # Wire supervisor with new enterprise features
    supervisor = SupervisorAgent(
        memory=memory,
        support_agent=support,
        triage_agent=triage,
        rag_service=rag,
        ticketing_service=ticketing,
        feedback_service=feedback,
        azure_foundry=af_client,
        config=config,
        auditor=auditor,
        telemetry=telemetry,
        rbac=rbac,
        analytics=analytics,
    )

    # Expose new features for CLI/interactive access
    supervisor.ticket_analyzer = ticket_analyzer
    supervisor.checklist_generator = checklist_generator
    supervisor.data_structurer = data_structurer
    supervisor.app_guidance = app_guidance
    supervisor.business_docs = business_docs

    return cast(SupervisorAgent, supervisor)
    return supervisor


def main(argv: list[str] | None = None):
    """Run the demo CLI. Use `--non-interactive` to build and exit (CI friendly),
    or `--demo` to run a scripted demo and exit."""
    parser = argparse.ArgumentParser(description="Agentic AI Support Platform (demo)")
    parser.add_argument(
        "--demo", action="store_true", help="Run a scripted demo and exit"
    )
    parser.add_argument(
        "--non-interactive",
        "-n",
        action="store_true",
        help="Build platform and exit (CI friendly)",
    )
    args = parser.parse_args(argv)

    load_dotenv()  # load from .env if present
    setup_logging()

    supervisor = build_platform()

    # Start metrics HTTP server in background (best-effort)
    try:
        from observability.metrics_server import start_metrics_server

        start_metrics_server()
    except Exception:
        logger.exception("Failed to start metrics server; continuing")

    # Non-interactive mode: used by CI to ensure the app boots
    if args.non_interactive:
        logger.info("Non-interactive mode: platform built successfully")
        # Print basic info to make test assertions easy
        print("platform_ok")
        return

    if args.demo:
        import demo_conversation as demo

        demo.run_demo(supervisor)
        return

    print("\n" + "=" * 60)
    print("Agentic AI Support Platform (Enterprise Edition)")
    print("=" * 60)
    print("\nCommands:")
    print("  demo              - Run a scripted demo")
    print("  metrics           - Print telemetry snapshot")
    print("  analytics         - View conversation analytics")
    print("  audit             - View recent audit events")
    print("  checklists        - Show available checklists")
    print("  checklist <type>  - Generate a checklist")
    print("  help              - Show this help")
    print("  quit              - Exit")
    print("\nOr type your question/request to get started!\n")

    try:
        while True:
            cmd = input("You> ").strip()
            cmd_l = cmd.lower()

            if cmd_l in ("quit", "exit"):
                break

            if cmd_l == "help":
                print("\nAvailable commands:")
                print("  demo              - Run a scripted demo")
                print("  metrics           - Print telemetry snapshot")
                print("  analytics         - View conversation analytics")
                print("  audit             - View recent audit events")
                print("  checklists        - Show available checklists")
                print("  checklist <type>  - Generate a checklist")
                continue

            if cmd_l == "demo":
                import demo_conversation as demo

                demo.run_demo(supervisor)
                continue

            if cmd_l == "metrics":
                supervisor.telemetry.print_summary()
                continue

            if cmd_l == "analytics":
                print(supervisor.analytics.generate_report())
                continue

            if cmd_l == "audit":
                recent = supervisor.auditor.tail(20)
                for e in recent:
                    print(e)
                continue

            if cmd_l == "checklists":
                available = supervisor.checklist_generator.list_available_checklists()
                print("\nAvailable checklists:")
                for item in available:
                    print(f"  - {item}")
                print()
                continue

            if cmd_l.startswith("checklist "):
                use_case = cmd_l.replace("checklist ", "").strip()
                print(supervisor.checklist_generator.generate_checklist(use_case, "markdown"))
                continue

            # Otherwise pass through to supervisor with a fresh session
            if cmd.strip():
                session_id = "interactive-session"
            res = supervisor.handle_message(session_id=session_id, message=cmd)
            # increment prom counters when applicable
            try:
                if (
                    res.get("intent") == "support"
                    and res.get("details", {}).get("support", {}).get("confidence", 0)
                    >= 0.9
                ):
                    from observability.metrics_server import SUPPORT_AUTO_SUGGESTS

                    SUPPORT_AUTO_SUGGESTS.inc()
                if res.get("intent") == "issue_report":
                    from observability.metrics_server import TRIAGE_RUNS

                    TRIAGE_RUNS.inc()
            except Exception:
                pass
            print("=>", res.get("answer", res))
    except (KeyboardInterrupt, EOFError):
        print()  # newline for neatness
        logger.info("Interactive session terminated")


if __name__ == "__main__":
    main()
