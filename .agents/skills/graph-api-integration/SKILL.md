---
name: graph-api-integration
description: 'Authenticate and fetch emails via Microsoft Graph API using MSAL. Use when: setting up OAuth2, retrieving PDF attachments, implementing incremental filtering, debugging auth.py or graph_client.py.'
---

# Graph API Integration

MSAL client-credentials OAuth2 authentication and incremental email retrieval.

## When to Use
- Initial Azure AD app registration setup
- MSAL token acquisition for Graph API
- Filtering and fetching emails with attachments
- Debugging authentication errors

## Key Components
- `mail/auth.py` — MSAL client-credentials token
- `mail/graph_client.py` — List messages, download PDFs
- Uses tenant admin consent for `Mail.Read` permission

## Procedures

**Azure AD setup (one-time, by Global Admin):**
1. Azure Portal → App registrations → New
2. Name: `PharmacyPipelineApp`
3. Note Client ID and Tenant ID
4. Create client secret (24 months max)
5. API permissions → Graph → Application → `Mail.Read` → Grant admin consent
6. Restrict to mailbox: Exchange Online PowerShell:
```powershell
New-ApplicationAccessPolicy -AppId <client_id> \
  -PolicyScopeGroupId ai@pharmacyrxinc.com \
  -AccessRight RestrictAccess
```
**Without this, app can read any mailbox in tenant.**

**Environment variables (.env):**
```
AZURE_TENANT_ID=<directory_id>
AZURE_CLIENT_ID=<app_id>
AZURE_CLIENT_SECRET=<secret_value>
MAILBOX_ADDRESS=ai@pharmacyrxinc.com
INITIAL_LOAD_SINCE=2024-01-01
```
**Never commit .env**

**Initial vs Incremental modes:**
- `--mode=initial` → fetch all since `INITIAL_LOAD_SINCE`
- `--mode=incremental` → fetch since `MAX(received_datetime)` from watermark

## Risk Mitigation
- **High**: Azure AD admin consent needed before Phase C
- **Low**: Client secret expires at 24 months → use Managed Identity on Azure to eliminate
