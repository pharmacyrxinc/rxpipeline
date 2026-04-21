"""Logger factory. Every module calls `get_logger(__name__)`.

Writes to a rotating file (10 MB × 5 backups) and to the console.
Log path and level are driven by LOG_FILE and LOG_LEVEL in .env.
"""
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from config.settings import settings


_FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
_DATEFMT = "%Y-%m-%d %H:%M:%S"
_configured = False


def _configure_root() -> None:
    global _configured
    if _configured:
        return

    settings.log_file.parent.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.setLevel(settings.log_level)

    formatter = logging.Formatter(_FORMAT, _DATEFMT)

    file_handler = RotatingFileHandler(
        settings.log_file,
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    root.addHandler(file_handler)
    root.addHandler(console_handler)
    _configured = True


def get_logger(name: str) -> logging.Logger:
    _configure_root()
    return logging.getLogger(name)
