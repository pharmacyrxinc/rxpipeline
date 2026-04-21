"""CLI entry point.

    uv run python main.py --mode=initial
    uv run python main.py --mode=incremental
"""
from __future__ import annotations

import argparse
import sys

from pipeline import run_pipeline
from utils.logger import get_logger


log = get_logger(__name__)


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="rxpipeline",
        description="Pharmacy prescription pipeline: Graph API → PyMuPDF → SQL Server.",
    )
    parser.add_argument(
        "--mode",
        choices=("initial", "incremental"),
        required=True,
        help="initial = fetch all emails since INITIAL_LOAD_SINCE; "
             "incremental = resume from the watermark.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    log.info("Pipeline starting in %s mode", args.mode)
    try:
        run_pipeline(mode=args.mode)
    except Exception:
        log.exception("Pipeline failed")
        return 1
    log.info("Pipeline finished successfully")
    return 0


if __name__ == "__main__":
    sys.exit(main())
