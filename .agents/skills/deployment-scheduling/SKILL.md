---
name: deployment-scheduling
description: 'Schedule daily pipeline runs via Windows Task Scheduler or Azure Functions. Use when: setting up cron jobs, registering Task Scheduler tasks, configuring Azure Timer Triggers, working with scheduler/setup_task.py.'
---

# Deployment and Scheduling

Run pipeline daily at 7 PM via Windows Task Scheduler or Azure Functions.

## When to Use
- Initial Task Scheduler setup (Windows on-prem)
- Azure Functions Timer Trigger deployment
- Debugging scheduler registration
- Monitoring scheduled execution

## Scheduling Modes

| Target | Cron | Command |
|--------|------|---------|
| Windows Task Scheduler | Daily 7 PM | `main.py --mode=incremental` |
| Azure Functions | `0 0 19 * * *` (UTC) | Timer Trigger → Python code |

## Procedures

**Windows Task Scheduler (one-time setup):**
```powershell
schtasks /create /tn "PharmacyPipeline_Daily" \
  /tr "C:\Python312\python.exe C:\Projects\RxPipeline\main.py --mode=incremental" \
  /sc DAILY /st 19:00 \
  /ru SYSTEM /rl HIGHEST /f
```

**Verify task:**
```powershell
schtasks /query /tn "PharmacyPipeline_Daily" /v
```

**Azure Functions deployment:**
1. Create Function App (Python runtime)
2. Add Timer Trigger: `0 0 19 * * *`
3. Deploy code from GitHub
4. Set app settings for `.env` variables:
   - `AZURE_TENANT_ID`
   - `AZURE_CLIENT_ID`
   - `AZURE_CLIENT_SECRET`
   - `SQL_SERVER`, `SQL_DATABASE`
5. Monitor in Application Insights

**Verify connectivity before scheduling:**
```bash
uv run python -c "from db.db_writer import test_connection; test_connection()"
```

## Risk Mitigation
- Verify all `.env` variables set before first run
- Test incremental mode manually before scheduling
- Monitor `processing_log` table after first scheduled execution
