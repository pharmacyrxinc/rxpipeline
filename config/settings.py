"""Typed configuration loaded from the .env file at the repo root.

Import `settings` from this module anywhere in the pipeline.
Missing required values raise at import time so failures happen early, not mid-run.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from dotenv import load_dotenv


REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env")


def _require(key: str) -> str:
    value = os.getenv(key)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable: {key}. "
            f"Copy .env.example to .env and fill in the value."
        )
    return value


def _optional(key: str, default: str) -> str:
    return os.getenv(key) or default


@dataclass(frozen=True)
class Settings:
    # Azure AD / Microsoft Graph
    azure_tenant_id: str
    azure_client_id: str
    azure_client_secret: str

    # Mailbox
    mailbox_address: str
    initial_load_since: date

    # SQL Server
    sql_server: str
    sql_database: str
    sql_driver: str

    # Logging
    log_file: Path
    log_level: str

    @property
    def sql_connection_string(self) -> str:
        return (
            f"DRIVER={{{self.sql_driver}}};"
            f"SERVER={self.sql_server};"
            f"DATABASE={self.sql_database};"
            f"Trusted_Connection=yes;"
            f"Encrypt=yes;"
            f"TrustServerCertificate=no;"
        )


def _load() -> Settings:
    return Settings(
        azure_tenant_id=_require("AZURE_TENANT_ID"),
        azure_client_id=_require("AZURE_CLIENT_ID"),
        azure_client_secret=_require("AZURE_CLIENT_SECRET"),
        mailbox_address=_require("MAILBOX_ADDRESS"),
        initial_load_since=date.fromisoformat(_require("INITIAL_LOAD_SINCE")),
        sql_server=_require("SQL_SERVER"),
        sql_database=_require("SQL_DATABASE"),
        sql_driver=_optional("SQL_DRIVER", "ODBC Driver 18 for SQL Server"),
        log_file=REPO_ROOT / _optional("LOG_FILE", "logs/pipeline.log"),
        log_level=_optional("LOG_LEVEL", "INFO").upper(),
    )


settings = _load()
