# 🧭 Knowledge Navigator - Quick Reference Guide

## Table of Contents
- [Installation](#installation)
- [API Endpoints](#api-endpoints)
- [Usage Examples](#usage-examples)
- [Commands](#commands)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)

---

## 🚀 Installation

### Step 1: Clone & Setup
```bash
cd HCLtech_Hackathon_gip
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Configure
```bash
cp .env.example .env
# Edit .env with your Azure credentials
```

### Step 3: Test
```bash
python test_navigator.py
```

### Step 4: Run
```bash
python api_main.py
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

---

## 📡 API Endpoints

### Health & Info

```bash
# Check service health
GET /api/health
→ { status, service, documents_indexed, azure_services }

# Get usage statistics
GET /api/stats
→ { active_sessions, total_messages, intent_distribution }

# Root endpoint
GET /
→ Service info and available endpoints
```

### Chat & Conversation

```bash
# Main chat endpoint
POST /api/chat
Body: { query, session_id?, user_id?, enable_actions? }
→ ChatResponse with answer, sources, actions, follow-ups

# Get session info
GET /api/sessions/{session_id}
→ Session history and metadata

# Export session
GET /api/sessions/{session_id}/export?format=json|markdown
→ Session as JSON or Markdown

# Clear session
DELETE /api/sessions/{session_id}
→ { message, session_id }
```

### Document Management

```bash
# Upload document
POST /api/ingest
Form: file (PDF, DOCX, TXT, MD)
→ IngestResponse { status, filename, chunks_created, document_id }

# Search documents
POST /api/search
Body: { query, source_filter?, top_k? }
→ { query, intent, sources_found, sources }

# Get recommendations
GET /api/recommendations?query=string&exclude_docs=doc1,doc2
→ { query, recommendations, count }

# Sync SharePoint
POST /api/sync-sharepoint?site_url=optional-url
→ { message, documents_synced, chunks_indexed }
```

### Content Processing

```bash
# Summarize content
POST /api/summarize
Body: { content, summary_type: "meeting|document|email|transcript" }
→ SummaryResponse { summary, key_decisions, action_items, follow_ups }

# Generate onboarding
POST /api/onboarding-checklist
Body: { role, department?, location? }
→ { role, department, checklist, generated_at }
```

---

## 💬 Usage Examples

### Example 1: Simple Query

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the remote work policy?"
  }'
```

**Response format:**
```json
{
  "answer": "Our remote work policy allows employees to work from home up to 3 days per week...",
  "intent": "POLICY_SEARCH",
  "sources": [
    {
      "title": "Remote Work Policy 2024",
      "relevance_score": 0.98,
      "source_type": "SharePoint",
      "url": "https://..."
    }
  ],
  "follow_up_queries": [
    "What about equipment allowances?",
    "How do I apply for remote status?"
  ]
}
```

---

### Example 2: Multi-turn Conversation

```python
import requests
import json

API = "http://localhost:8000/api"

# Turn 1: Initial question
response1 = requests.post(f"{API}/chat", json={
    "query": "What benefits do we offer?"
})
session_id = response1.json().get("session_id")

# Turn 2: Follow-up using same session
response2 = requests.post(f"{API}/chat", json={
    "query": "What about health insurance?",
    "session_id": session_id
})

# System uses context from Turn 1 for Turn 2
print(response2.json()["answer"])
```

---

### Example 3: Document Upload & Query

```python
import requests

API = "http://localhost:8000/api"

# Upload document
with open("company_policies.pdf", "rb") as f:
    files = {"file": f}
    ingest_response = requests.post(f"{API}/ingest", files=files)
    print(ingest_response.json())

# Query about it immediately
import time
time.sleep(2)  # Give indexing time

query_response = requests.post(f"{API}/chat", json={
    "query": "What does our policy say about remote work?"
})
print(query_response.json()["answer"])
```

---

### Example 4: Summarization

```bash
# Summarize a meeting transcript
curl -X POST "http://localhost:8000/api/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "John: Today we discuss Q1 goals. Meeting notes...",
    "summary_type": "meeting"
  }'
```

---

### Example 5: Onboarding Automation

```bash
# Generate onboarding for new hire
curl -X POST "http://localhost:8000/api/onboarding-checklist" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "Software Engineer",
    "department": "Engineering",
    "location": "Bangalore"
  }'
```

Output:
```markdown
# Onboarding Checklist: Software Engineer

## Week 1: Setup & Orientation
- [ ] Receive laptop
- [ ] Setup dev environment
- [ ] HCLTech email active
- [ ] GitHub access
- [ ] Meet team

## Week 2: Technical
- [ ] Dev setup complete
- [ ] First commit
- [ ] Code review training
...
```

---

## 🔧 Commands

### Start API Server
```bash
# Development (with auto-reload)
python api_main.py

# Or with Uvicorn
uvicorn api_main:app --reload --port 8000

# Production (4 workers)
uvicorn api_main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Run Tests
```bash
# Full component test
python test_navigator.py

# Individual component tests
python config.py              # Test configuration
python query_agent.py         # Test intent classification
python conversation_memory.py # Test session management
python knowledge_navigator.py # Test orchestration
```

### View API Documentation
```
http://localhost:8000/docs          # Swagger UI
http://localhost:8000/redoc         # ReDoc UI
http://localhost:8000/openapi.json  # OpenAPI spec
```

### Check Logs
```bash
# Real-time logs
tail -f logs/navigator.log

# Filter errors
grep ERROR logs/navigator.log

# Count intents
grep "Intent:" logs/navigator.log | sort | uniq -c
```

---

## ⚙️ Configuration

### .env File

```env
# Azure Services
AZURE_OPENAI_API_KEY=your-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net/
AZURE_SEARCH_API_KEY=your-search-key

# Search Settings
TOP_K_RESULTS=5         # Docs to retrieve
CHUNK_SIZE=1024         # Bytes per chunk
ENABLE_SEMANTIC_RERANKING=True

# LLM Settings
TEMPERATURE=0.2         # 0.1=precise, 0.9=creative
MAX_TOKENS=2000         # Max response length

# App Settings
DEBUG=False
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Intent Types

Available intents returned by system:

```
POLICY_SEARCH           → HR, benefits, compliance questions
TECHNICAL_DOCS          → Engineering, architecture, tools
SUMMARY_REQUEST         → Summarize meetings or documents
TASK_AUTOMATION         → Checklists, artifacts, templates
ONBOARDING_REQUEST      → New employee setup
RECOMMENDATION_REQUEST  → Document recommendations
GENERAL_KNOWLEDGE       → Company info, culture, people
```

---

## 🚨 Troubleshooting

### Problem: "AZURE_OPENAI_API_KEY not set"

**Solution:**
```bash
# Check .env file exists and is in project root
ls -la | grep .env

# Verify file has the key
grep AZURE_OPENAI_API_KEY .env

# If missing, copy example and fill it
cp .env.example .env
# Edit .env with your credentials
```

---

### Problem: "Connection refused on port 8000"

**Solution:**
```bash
# Check if API is running
ps aux | grep api_main

# Check port availability
lsof -i :8000

# Kill existing process if needed
kill -9 <PID>

# Try different port
python -m uvicorn api_main:app --port 8001
```

---

### Problem: "No documents in search index"

**Solution:**
```bash
# Upload a document first
curl -X POST "http://localhost:8000/api/ingest" \
  -F "file=@sample.pdf"

# Check status
curl http://localhost:8000/api/health

# Expected: documents_indexed should increase
```

---

### Problem: "Search returns empty results"

**Solution:**
```bash
# Try simpler query (fewer keywords)
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "remote work"}'  # Instead of complex query

# Check if documents are actually indexed
curl http://localhost:8000/api/health

# If 0 documents, upload test document
curl -X POST "http://localhost:8000/api/ingest" \
  -F "file=@test.pdf"
```

---

### Problem: "Response is slow (>10s)"

**Solution:**
```env
# In .env, reduce these:
TOP_K_RESULTS=3              # Instead of 5
ENABLE_SEMANTIC_RERANKING=False  # Disable reranking
TEMPERATURE=0.1              # Reduce randomness

# Or reduce chunk processing
CHUNK_SIZE=512               # Smaller chunks
```

---

### Problem: "Module not found" errors

**Solution:**
```bash
# Reinstall requirements  
pip install -r requirements.txt --force-reinstall

# Or update pip first
pip install --upgrade pip
pip install -r requirements.txt

# Verify installation
python -c "import models_schemas; print('✅ OK')"
```

---

## 📊 Useful Curl Snippets

### Test Health
```bash
curl -s http://localhost:8000/api/health | python -m json.tool
```

### Send Chat Query (Pretty Print)
```bash
curl -s -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "test"}' | python -m json.tool | head -50
```

### Upload Document
```bash
curl -X POST "http://localhost:8000/api/ingest" \
  -F "file=@document.pdf" \
  -v
```

### Get Stats
```bash
curl -s http://localhost:8000/api/stats | python -m json.tool
```

### Get Session Info
```bash
curl -s http://localhost:8000/api/sessions/SESSION_ID | python -m json.tool
```

---

## 🔐 Security Tips

```bash
# Never commit .env file
echo ".env" >> .gitignore

# Rotate keys regularly
# (Regenerate in Azure Portal)

# Use HTTPS in production
# (Configure nginx/reverse proxy with SSL)

# Limit CORS origins in production
CORS_ORIGINS=https://yourdomain.com

# Enable authentication
# (Add Azure AD middleware - see docs)
```

---

## 📈 Performance Benchmarks

```
Operation               Time        Tokens
─────────────────────────────────────────
Intent Classification   ~100ms      50-100
Embedding Generation    ~200ms      10-100
Search Retrieval        ~150ms      N/A
LLM Generation          ~2-3s       300-1000
─────────────────────────────────────────
Total (avg)             ~2.5-4.5s   400-1200
```

---

## 🎯 Pro Tips

1. **Use session_id for context**: Reuse session IDs to maintain conversation context
2. **Filter by source**: Add `?source_filter=SharePoint` to narrow searches
3. **Adjust top_k**: Use `top_k=3` for faster searches, `top_k=10` for comprehensive
4. **Enable actions**: Set `enable_actions=true` to get suggested next steps
5. **Export sessions**: Use `/export?format=markdown` to document conversations

---

## 📞 Quick Reference

| Need | Command |
|------|---------|
| Start API | `python api_main.py` |
| Run tests | `python test_navigator.py` |
| Check health | `curl http://localhost:8000/api/health` |
| Upload doc | `curl -F "file=@doc.pdf" http://localhost:8000/api/ingest` |
| Ask question | `curl -X POST http://localhost:8000/api/chat -d '{"query":"..."}' ` |
| View docs | `http://localhost:8000/docs` |
| Kill server | `Ctrl+C` |

---

**Version": 2.0  
**Last Updated**: December 2024
