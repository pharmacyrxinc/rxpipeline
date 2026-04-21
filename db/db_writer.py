"""SQL Server access layer. Phase A has only `test_connection`;
MERGE upsert, watermark writes, and log writes land in Phase D.
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import pyodbc

from config.settings import settings
from utils.logger import get_logger


log = get_logger(__name__)


@contextmanager
def get_connection() -> Iterator[pyodbc.Connection]:
    conn = pyodbc.connect(settings.sql_connection_string, timeout=10)
    try:
        yield conn
    finally:
        conn.close()


def test_connection() -> None:
    """Phase A deliverable: prove pyodbc can reach the target SQL Server.

    Prints the server version on success; raises pyodbc.Error on failure.
    """
    log.info(
        "Testing SQL Server connection to %s / %s ...",
        settings.sql_server,
        settings.sql_database,
    )
    with get_connection() as conn:
        row = conn.cursor().execute("SELECT @@VERSION").fetchone()
        log.info("Connection OK. Server version: %s", row[0].splitlines()[0])
