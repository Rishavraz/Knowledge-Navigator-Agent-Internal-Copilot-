# 🚀 Quick Start Guide - New Features

## What's New

Your HCLTech Knowledge Navigator now includes:

1. ✔️ **Multi-Step Reasoning** - Azure AI Foundry pattern for complex queries
2. ✔️ **Contextual Actions** - Open files, send emails, route tasks
3. ✔️ **Automated Data Sync** - Scheduled SharePoint indexing
4. ✔️ **Copilot Studio Integration** - Deploy as M365 Copilot

---

## 1. Start the Enhanced Backend

```bash
cd backend
python app/main.py
```

The server now includes:
- ✅ Automated data sync scheduler (runs every 6 hours)
- ✅ New reasoning endpoint: `/api/reason`
- ✅ New actions endpoint: `/api/actions/execute`

---

## 2. Test Multi-Step Reasoning

### Simple Query (existing)
```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the remote work policy?"}'
```

### Complex Query (NEW - with reasoning)
```bash
curl -X POST "http://localhost:8000/api/reason" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Compare remote work policies across departments and identify best practices"
  }'
```

**Response includes:**
- Reasoning steps (how the query was broken down)
- Sub-queries executed
- Synthesized answer
- All sources used

---

## 3. Test Contextual Actions

### Open a File
```bash
curl -X POST "http://localhost:8000/api/actions/execute?action_type=open_file" \
  -H "Content-Type: application/json" \
  -d '{"file_path": "C:/path/to/document.pdf"}'
```

### Route Query to Department
```bash
curl -X POST "http://localhost:8000/api/actions/execute?action_type=route_query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Need help with benefits enrollment",
    "department": "HR"
  }'
```

### Create Task
```bash
curl -X POST "http://localhost:8000/api/actions/execute?action_type=create_task" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Review policy document",
    "description": "Review new remote work policy",
    "assignee": "manager@hcltech.com"
  }'
```

### Send Summary Email
```bash
curl -X POST "http://localhost:8000/api/actions/execute?action_type=send_email" \
  -H "Content-Type: application/json" \
  -d '{
    "summary": "Meeting summary: Discussed Q4 goals...",
    "recipient": "team@hcltech.com",
    "subject": "Meeting Summary - Q4 Planning"
  }'
```

---

## 4. Verify Automated Data Sync

The scheduler automatically syncs SharePoint every 6 hours. Check status:

```bash
# Check health (includes sync status)
curl http://localhost:8000/api/health

# Manual sync (if needed)
curl -X POST "http://localhost:8000/api/sync-sharepoint"
```

---

## 5. Deploy to Microsoft Copilot Studio

### Quick Deploy (5 minutes)

```bash
# 1. Deploy API to Azure
az webapp up --name hcltech-knowledge-api --runtime "PYTHON:3.11"

# 2. Configure environment
az webapp config appsettings set \
  --name hcltech-knowledge-api \
  --settings \
    AZURE_OPENAI_API_KEY="your-key" \
    AZURE_OPENAI_ENDPOINT="your-endpoint" \
    AZURE_SEARCH_ENDPOINT="your-search" \
    AZURE_SEARCH_API_KEY="your-search-key"

# 3. Get API URL
az webapp show --name hcltech-knowledge-api --query defaultHostName -o tsv
```

### Configure Copilot Studio

1. Go to https://copilotstudio.microsoft.com
2. Create new copilot: "HCLTech Knowledge Navigator"
3. Import `copilot-manifest.json`
4. Update API endpoint to your Azure URL
5. Test in Copilot Studio
6. Publish to Microsoft 365

**Full guide**: See `docs/COPILOT_STUDIO_GUIDE.md`

---

## 6. Test End-to-End Flow

### Scenario: New Employee Onboarding

```bash
# 1. Ask for onboarding checklist
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "I need an onboarding checklist for a new Software Engineer",
    "enable_actions": true
  }'

# Response includes:
# - Checklist from internal docs
# - Action: "Download checklist as PDF"
# - Action: "Send to manager"
# - Follow-up: "What training is required?"

# 2. Execute action to export PDF
curl -X POST "http://localhost:8000/api/actions/execute?action_type=export_pdf" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "[checklist content]",
    "filename": "onboarding-checklist.pdf"
  }'

# 3. Execute action to send email
curl -X POST "http://localhost:8000/api/actions/execute?action_type=send_email" \
  -H "Content-Type: application/json" \
  -d '{
    "summary": "[checklist content]",
    "recipient": "manager@hcltech.com",
    "subject": "Onboarding Checklist - New Software Engineer"
  }'
```

---

## 7. Monitor and Debug

### Check API Health
```bash
curl http://localhost:8000/api/health
```

### View Statistics
```bash
curl http://localhost:8000/api/stats
```

### Check Logs
```bash
# If running locally
# Logs appear in console

# If deployed to Azure
az webapp log tail --name hcltech-knowledge-api
```

---

## Architecture Overview

```
User Query
    ↓
[Intent Classification] → Determines query type
    ↓
[Reasoning Agent] → Breaks down complex queries (NEW)
    ↓
[Retrieval Agent] → Searches Azure AI Search
    ↓
[Knowledge Navigator] → Synthesizes answer
    ↓
[Actions Service] → Suggests contextual actions (NEW)
    ↓
Response with:
- Answer
- Reasoning steps (NEW)
- Sources
- Actions (NEW)
- Follow-ups
```

---

## API Endpoints Summary

### Existing Endpoints
- `POST /api/chat` - Main conversational RAG
- `POST /api/search` - Advanced search
- `POST /api/ingest` - Upload documents
- `POST /api/summarize` - Summarize content
- `POST /api/onboarding-checklist` - Generate onboarding
- `POST /api/sync-sharepoint` - Sync SharePoint

### NEW Endpoints
- `POST /api/reason` - Multi-step reasoning
- `POST /api/actions/execute` - Execute contextual actions

---

## Configuration

### Required Environment Variables
```bash
# Azure OpenAI
AZURE_OPENAI_API_KEY=your-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-large

# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net/
AZURE_SEARCH_API_KEY=your-search-key
AZURE_SEARCH_INDEX_NAME=knowledge-navigator-index

# SharePoint (Optional)
SHAREPOINT_TENANT_ID=your-tenant-id
SHAREPOINT_CLIENT_ID=your-client-id
SHAREPOINT_CLIENT_SECRET=your-client-secret
SHAREPOINT_SITE_ID=your-site-id
```

---

## Troubleshooting

### Issue: Scheduler not starting
**Solution**: Check logs for scheduler initialization. Ensure async support is enabled.

### Issue: Actions not executing
**Solution**: Verify action_type parameter matches supported actions:
- `open_file`
- `send_email`
- `route_query`
- `create_task`
- `export_pdf`

### Issue: Reasoning endpoint slow
**Solution**: Reasoning executes multiple sub-queries. This is expected. Typical response time: 3-5 seconds.

### Issue: Copilot Studio not connecting
**Solution**: 
1. Verify API is deployed and accessible
2. Check CORS settings allow Copilot Studio domain
3. Verify Azure AD authentication is configured

---

## Next Steps

1. ✅ Test all new endpoints locally
2. ✅ Configure SharePoint credentials
3. ✅ Deploy to Azure App Service
4. ✅ Import to Copilot Studio
5. ✅ Test in Microsoft Teams
6. ✅ Publish to organization
7. ✅ Gather user feedback

---

## Support

- **Documentation**: See `IMPLEMENTATION_CHECKLIST.md` for detailed status
- **Deployment**: See `docs/COPILOT_STUDIO_GUIDE.md` for Copilot Studio setup
- **API Docs**: http://localhost:8000/docs (when running locally)

---

**Status**: All objectives complete ✅
**Ready for**: Testing and deployment
