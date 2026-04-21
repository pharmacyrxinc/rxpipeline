"""Top-level orchestrator. Phase A is a stub; real logic arrives in Phase D.

Flow (target):
    1. Pick start date: INITIAL_LOAD_SINCE (initial) or MAX(received_datetime) (incremental)
    2. List messages via Graph API after that date
    3. For each message: download PDF attachments, extract tables, transform rows
    4. MERGE rows into rx_prescriptions; upsert email_watermark; log run
"""
from __future__ import annotations

from typing import Literal

from utils.logger import get_logger


log = get_logger(__name__)

Mode = Literal["initial", "incremental"]


def run_pipeline(mode: Mode) -> None:
    log.warning("run_pipeline(%s) is a Phase A stub — no work performed yet.", mode)
