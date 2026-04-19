# RxPipeline — Pharmacy Data Pipeline

## Project Overview

Production-grade pharmacy prescription pipeline that:
1. Reads PDF attachments from the `ai@pharmacyrxinc.com` mailbox via Microsoft Graph API (MSAL OAuth2)
2. Extracts prescription table data using PyMuPDF (`fitz`) — no Java/tabula dependency
3. Writes structured records to SQL Server via pyodbc with MERGE upsert (deduplication on `RXNO, DATEF`)
4. Runs daily at 7 PM via Windows Task Scheduler or Azure Functions (Timer Trigger)

## Module Structure

```
pharmacy_pipeline/
├── main.py                  # CLI entry: --mode=initial | incremental
├── pipeline.py              # Top-level orchestrator
├── config/
│   └── settings.py          # Typed config loaded from .env
├── mail/                    # Named 'mail/' — avoids conflict with stdlib email
│   ├── auth.py              # MSAL client-credentials token acquisition
│   └── graph_client.py      # List messages, download PDF attachments
├── pdf/
│   ├── extractor.py         # PyMuPDF page.find_tables() extraction
│   ├── normalizer.py        # Data normalisation (replaces 50+ df.replace hacks)
│   └── transformer.py       # Maps extracted cells → 23-column schema
├── db/
│   ├── schema.sql           # DDL — run once before first use
│   └── db_writer.py         # MERGE upsert + watermark + log writes
├── utils/
│   ├── logger.py            # RotatingFileHandler + console handler
│   └── retry.py             # Exponential backoff for Graph API 429s
├── scheduler/
│   ├── setup_task.py        # Registers Windows Task Scheduler task
│   └── task_scheduler.xml   # Importable XML for portability
├── .env                     # Credentials — NEVER committed to source control
├── .env.example             # Template committed to repo
└── requirements.txt
```

## SQL Server Tables

| Table | Purpose |
|---|---|
| `rx_prescriptions` | Core prescription data — 23 extracted columns + metadata |
| `email_watermark` | Tracks processed emails; drives incremental load |
| `processing_log` | Audit log of each pipeline run |

Unique constraint: `(RXNO, DATEF)` — MERGE upsert prevents duplicates.

## Two Operating Modes

| Mode | Command | Behaviour |
|---|---|---|
| Initial load (run once) | `python main.py --mode=initial` | Fetches ALL emails back to `INITIAL_LOAD_SINCE`. Skips message IDs already in `email_watermark`. Fully resumable. |
| Incremental (daily 7 PM) | `python main.py --mode=incremental` | Queries `MAX(received_datetime)` from `email_watermark` as start filter. Only new emails processed. |

## Environment Variables (.env)

```
AZURE_TENANT_ID=
AZURE_CLIENT_ID=
AZURE_CLIENT_SECRET=
MAILBOX_ADDRESS=ai@pharmacyrxinc.com
INITIAL_LOAD_SINCE=2024-01-01
SQL_SERVER=
SQL_DATABASE=
SQL_DRIVER=ODBC Driver 18 for SQL Server
```

Never commit `.env`. Always use `.env.example` as the template.

## Key Technology Decisions

| Concern | Choice | Reason |
|---|---|---|
| PDF extraction | PyMuPDF / fitz `find_tables()` | Pure Python, already installed v1.27.1, returns real cell objects |
| Email source | Microsoft Graph API + MSAL | Secure OAuth2, incremental date filtering, no plaintext credentials |
| Output | SQL Server via pyodbc | Queryable, deduplicatable, auditable |
| Credentials | `.env` via python-dotenv | Never committed; Managed Identity preferred on Azure |

## Phased Implementation

- **Phase A** — Foundation: skeleton, settings, logger, schema.sql, DB connection test
- **Phase B** — PDF Extraction (highest risk): extractor, normalizer, transformer; test on real PDFs
- **Phase C** — Graph API Email Client: auth.py, graph_client.py, incremental filter
- **Phase D** — Pipeline Integration: pipeline.py, watermark logic, end-to-end test
- **Phase E** — Scheduler Setup: Windows Task Scheduler or Azure Functions deployment
- **Phase F** — Hardening + Migration: retry logic, error paths, import existing combine.csv

## Key Risks

| Risk | Level | Mitigation |
|---|---|---|
| PDF format variability | High | Fall back from `strategy='lines_strict'` to `strategy='text'` |
| Azure AD admin consent | High | Start with tenant admin in parallel with Phase B |
| ODBC Driver missing | Medium | Verify: `python -c "import pyodbc; print(pyodbc.drivers())"` |
| combine.csv 101-column gap | Low | Only 23 columns extracted; add NULL-able columns if confirmed needed |
| Client secret expiry | Low | 24-month max; prefer Managed Identity on Azure to eliminate entirely |

## Azure AD App Registration (One-Time, by Global Admin)

1. Azure Portal → AAD → App registrations → New → Name: `PharmacyPipelineApp`
2. Note: Application (client) ID and Directory (tenant) ID
3. Certificates & secrets → New client secret (24 months) → copy Value immediately
4. API permissions → Microsoft Graph → Application → `Mail.Read` → Grant admin consent
5. Restrict to single mailbox (Exchange Online PowerShell):
   ```powershell
   New-ApplicationAccessPolicy -AppId <client_id> -PolicyScopeGroupId ai@pharmacyrxinc.com -AccessRight RestrictAccess -Description "Pipeline only"
   ```
   **Without step 5 the app can read any mailbox in the tenant.**

## Scheduling — Recommended: Azure Functions Timer Trigger

Cron for 7 PM UTC daily: `0 0 19 * * *`

Use Windows Task Scheduler for on-prem/local machine (no Azure subscription required):
```
schtasks /create /tn "PharmacyPipeline_Daily" /tr "C:\Python312\python.exe C:\Projects\RxPipeline\main.py --mode=incremental" /sc DAILY /st 19:00 /ru SYSTEM /rl HIGHEST /f
```

## Branching Rules

- **All code changes must be committed to `develop`** — never directly to `main`
- **`main` is PR-only** — merges from `develop` via pull request only
- Local git hooks in `.githooks/` enforce this on commit and push
- GitHub branch protection rules enforce this server-side (see setup below)

### First-time local setup (run once after cloning)
```bash
git config core.hooksPath .githooks
```

### GitHub Branch Protection (configure once in repo settings)
Go to GitHub → Settings → Branches → Add rule for `main`:
- [x] Require a pull request before merging
- [x] Require approvals (1 minimum)
- [x] Do not allow bypassing the above settings

## Package Manager — uv (always use uv, never pip or pip3 directly)

```bash
# First-time setup
uv venv
uv pip install -r requirements.txt

# Add a new package
uv pip install <package>

# Sync after pulling changes
uv pip install -r requirements.txt

# Run any python command inside the venv
uv run python main.py --mode=incremental
```

Never use `pip`, `pip3`, or `python -m pip` — always `uv pip` or `uv run`.

## Development Commands

```bash
# Verify DB connection
uv run python -c "from db.db_writer import test_connection; test_connection()"

# Verify ODBC drivers available
uv run python -c "import pyodbc; print(pyodbc.drivers())"

# Run initial historical load
uv run python main.py --mode=initial

# Run incremental load
uv run python main.py --mode=incremental
```

## Dependencies

```
pymupdf>=1.23.0       # PDF extraction (installed: v1.27.1)
msal>=1.25.0          # Graph API OAuth2
requests>=2.31.0      # HTTP calls to Graph API
pyodbc>=5.0.0         # SQL Server (requires ODBC Driver 17 or 18)
pandas>=2.0.0         # Data manipulation (installed: v2.x)
python-dotenv>=1.0.0  # .env loading
```
