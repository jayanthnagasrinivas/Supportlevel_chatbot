"""Configuration loader and feature flags for the agent platform."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Config:
    self_clarify_threshold: float = 0.8
    demo_mode: str = "demo_safe"  # demo_fast | demo_safe | demo_verbose
    logging_level: str = "INFO"
    ticketing_dry_run: bool = True
    confidence_auto_suggest: float = 0.9
    confidence_ask_confirm: float = 0.7


def load_config() -> Config:
    demo_mode = os.getenv("DEMO_MODE", "demo_safe")
    dry = os.getenv("TICKETING_DRY_RUN")
    ticketing_dry_run = True if (dry is None or str(dry).lower() != "false") else False
    return Config(
        self_clarify_threshold=float(os.getenv("SELF_CLARIFY_THRESHOLD", 0.8)),
        demo_mode=demo_mode,
        logging_level=os.getenv("LOG_LEVEL", "INFO"),
        ticketing_dry_run=ticketing_dry_run,
        confidence_auto_suggest=float(os.getenv("CONFIDENCE_AUTO_SUGGEST", 0.9)),
        confidence_ask_confirm=float(os.getenv("CONFIDENCE_ASK_CONFIRM", 0.7)),
    )
