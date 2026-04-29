---
name: database-operations
description: 'Work with SQL Server, MERGE upsert, watermarking, and audit logs. Use when: writing records with deduplication, implementing incremental loads, querying email_watermark, working with db_writer.py or schema.sql.'
---

# Database Operations

SQL Server integration with MERGE upsert, incremental processing, and audit logging.

## When to Use
- Implementing MERGE upsert (deduplication on `RXNO, DATEF`)
- Watermarking processed emails for incremental loads
- Audit logging of pipeline runs
- Schema setup and validation

## Key Components
- `db/schema.sql` — DDL (run once before first use)
- `db/db_writer.py` — MERGE upsert, watermark tracking, log writes
- Tables: `rx_prescriptions`, `email_watermark`, `processing_log`

## Procedures

**MERGE upsert records:**
1. Prepare DataFrame with 23 columns + metadata
2. Call `db_writer.insert_or_update()`
3. Unique constraint: `(RXNO, DATEF)` prevents duplicates
4. Log operation to `processing_log`

**Incremental load setup:**
1. Query `MAX(received_datetime)` from `email_watermark`
2. Use as start date for Graph API filter
3. Update watermark after processing batch
4. Ensures no reprocessing on retry

**Verify ODBC driver:**
```
uv run python -c "import pyodbc; print(pyodbc.drivers())"
```
Must show: `ODBC Driver 17 for SQL Server` or `ODBC Driver 18 for SQL Server`

## Risk Mitigation
- **Medium**: ODBC Driver missing → verify drivers installed
- Always run `schema.sql` once before first incremental load
