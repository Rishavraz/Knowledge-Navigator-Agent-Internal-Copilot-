# 🧭 DEPLOYMENT & SETUP GUIDE
## HCLTech Knowledge Navigator Agent

---

## 📋 Quick Start

### Prerequisites
- Python 3.10+
- Azure Account with:
  - Azure OpenAI (GPT-4o deployment)
  - Azure AI Search 
  - Azure AI Foundry (recommended)
  - Optional: SharePoint/Microsoft 365

### 1. Environment Setup

```bash
# Clone or download the project
cd HCLtech_Hackathon_gip

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Azure Configuration

Create a `.env` file in the project root:

```bash
# Azure OpenAI
AZURE_OPENAI_API_KEY=your-azure-openai-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-02-01
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4o
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-3-large

# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://your-search-resource.search.windows.net/
AZURE_SEARCH_API_KEY=your-search-api-key
AZURE_SEARCH_INDEX_NAME=knowledge-navigator-index

# SharePoint (Optional)
SHAREPOINT_TENANT_ID=your-tenant-id
SHAREPOINT_CLIENT_ID=your-client-id
SHAREPOINT_CLIENT_SECRET=your-client-secret
SHAREPOINT_SITE_ID=your-site-id

# Application Settings
DEBUG=False
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
TOP_K_RESULTS=5
TEMPERATURE=0.2
MAX_TOKENS=2000
```

### 3. Azure Services Setup

#### A. Create Azure OpenAI Deployment

```bash
# Using Azure CLI
az cognitiveservices account deployment create \
  --resource-group your-rg \
  --name your-openai-resource \
  --deployment-name gpt-4o \
  --model-name gpt-4o \
  --model-version 2024-02-15 \
  --sku Standard

# For embeddings
az cognitiveservices account deployment create \
  --resource-group your-rg \
  --name your-openai-resource \
  --deployment-name text-embedding-3-large \
  --model-name text-embedding-3-large \
  --model-version 1 \
  --sku Standard
```

#### B. Create Azure AI Search Index

```bash
# The system will auto-create when you start the API:
python api_main.py
```

Or manually:
```bash
# Using Azure CLI
az search service create \
  --resource-group your-rg \
  --name your-search-service \
  --sku basic
```

#### C. Configure SharePoint (Optional)

1. **Register Azure App**:
   - Go to Azure AD → App registrations
   - Create new registration
   - Add API permissions: `Sites.Read.All`
   - Create client secret

2. **Get SharePoint Site ID**:
   ```bash
   # Using Graph Explorer or REST
   GET: https://graph.microsoft.com/v1.0/sites
   ```

3. **Add to .env**:
   ```
   SHAREPOINT_TENANT_ID=<tenant-id>
   SHAREPOINT_CLIENT_ID=<app-id>
   SHAREPOINT_CLIENT_SECRET=<secret>
   SHAREPOINT_SITE_ID=<site-id>
   ```

---

## 🚀 Running the Agent

### Backend (FastAPI)

```bash
# Development mode
python api_main.py

# Or with Uvicorn directly
uvicorn api_main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn api_main:app --host 0.0.0.0 --port 8000 --workers 4
```

API will be available at:
- 🌐 **API Docs**: http://localhost:8000/docs
- 🏥 **Health Check**: http://localhost:8000/api/health
- 💬 **Chat Endpoint**: http://localhost:8000/api/chat

### Frontend (React)

```bash
# In a separate terminal
cd frontend

# Install dependencies (if not already done)
npm install

# Start development server
npm start

# Or with Vite
npm run dev
```

Frontend will be available at: http://localhost:3000

---

## 📚 Core Features

### 1. Conversational RAG
```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the remote work policy?",
    "enable_actions": true
  }'
```

### 2. Document Ingestion
```bash
curl -X POST "http://localhost:8000/api/ingest" \
  -F "file=@policy_document.pdf"
```

### 3. Content Summarization
```bash
curl -X POST "http://localhost:8000/api/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Meeting transcript...",
    "summary_type": "meeting"
  }'
```

### 4. Onboarding Automation
```bash
curl -X POST "http://localhost:8000/api/onboarding-checklist" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "Software Engineer",
    "department": "Engineering"
  }'
```

### 5. SharePoint Sync
```bash
curl -X POST "http://localhost:8000/api/sync-sharepoint" \
  -H "Content-Type: application/json"
```

---

## 🔍 Project Structure

```
HCLtech_Hackathon_gip/
├── config.py                      # Configuration management
├── models_schemas.py              # Pydantic data models
├── query_agent.py                 # Intent classification
├── retrieval_agent.py             # Hybrid search & RAG
├── task_agent.py                  # Automation tasks
├── conversation_memory.py         # Session management
├── knowledge_navigator.py         # Main orchestrator
├── api_main.py                    # FastAPI backend
│
├── azure_openai_client.py         # Azure OpenAI wrapper
├── azure_search_client.py         # Azure Search wrapper
├── sharepoint_connector.py        # SharePoint integration
├── ingestion.py                   # Document ingestion
│
├── App.jsx                        # React frontend
├── requirements.txt               # Python dependencies
└── README.md                      # Documentation
```

---

## 🧪 Testing

### 1. Test Configuration
```bash
python config.py
```

### 2. Test Intent Classification
```bash
python query_agent.py
```

### 3. Test Conversation Memory
```bash
python conversation_memory.py
```

### 4. Test Full API
```bash
# Start API
python api_main.py

# In another terminal, run tests
pytest tests/ -v
```

---

## 📊 Monitoring & Logs

### Application Logs
```bash
# Real-time logs
tail -f logs/navigator.log

# With filtering
grep "ERROR" logs/navigator.log
```

### Health Monitoring
```bash
# Check service health
curl http://localhost:8000/api/health

# Check usage stats
curl http://localhost:8000/api/stats
```

### Performance Metrics
- Response time (ms): Includes retrieval + generation
- Tokens used: Approximate count per response
- Source count: Number of documents retrieved
- Session metrics: Active sessions, message history

---

## 🔐 Security Best Practices

### 1. Environment Variables
```bash
# Never commit .env file
echo ".env" >> .gitignore

# Use Azure Key Vault for production
az keyvault secret set --vault-name your-kv --name azure-openai-key --value YOUR_KEY
```

### 2. API Keys
```bash
# Rotate keys periodically
az cognitiveservices account keys regenerate \
  --resource-group your-rg \
  --name your-resource \
  --key-name key1
```

### 3. Rate Limiting
```python
# Will be implemented with FastAPI middleware
from fastapi_limiter import FastAPILimiter
from fastapi_limiter.util import get_remote_address
```

### 4. User Authentication
```python
# Recommended: Azure AD integration
# See: https://github.com/Azure-Samples/ms-identity-python-webapp
```

---

## 🚨 Troubleshooting

### Issue: "AZURE_OPENAI_API_KEY not set"
```bash
# Check .env file exists and has correct keys
cat .env | grep AZURE_OPENAI_API_KEY

# Verify API key format
# Should start with: "sk-" or similar
```

### Issue: "Connection refused on localhost:8000"
```bash
# Verify API is running
ps aux | grep api_main

# Check port availability
lsof -i :8000

# Try different port
uvicorn api_main:app --port 8001
```

### Issue: "No documents indexed"
```bash
# Upload a document first
curl -X POST "http://localhost:8000/api/ingest" \
  -F "file=@sample.pdf"

# Check index status
curl http://localhost:8000/api/health
```

### Issue: "Search results are empty"
```bash
# Verify Azure Search connectivity
curl -X GET \
  "https://YOUR-SEARCH.search.windows.net/indexes/knowledge-navigator-index/stats?api-version=2023-11-01" \
  -H "api-key: YOUR_SEARCH_KEY"
```

---

## 📈 Performance Tuning

### 1. Chunk Size Optimization
```python
# Smaller chunks = more results, slower
# Larger chunks = fewer results, faster
CHUNK_SIZE = 1024      # Default
CHUNK_OVERLAP = 128    # Default

# For technical docs: 512-1024
# For policies: 256-512
```

### 2. Search Top-K
```python
TOP_K_RESULTS = 5  # Default
# Higher = more comprehensive, slower
# Lower = faster, less context
```

### 3. Temperature Tuning
```python
TEMPERATURE = 0.2  # Default (more factual)
# 0.1 = Very precise, factual
# 0.5 = Balanced
# 0.9 = More creative, risky
```

### 4. Semantic Reranking
```python
ENABLE_SEMANTIC_RERANKING = True  # Default
# Improves relevance but adds latency
```

---

## 📝 API Rate Limits

Currently unlimited. For production, add:

```python
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    # 100 requests per minute
    pass
```

---

## 🤝 Contributing

### Adding New Agents
1. Create `agents/new_agent.py`
2. Implement core logic
3. Register in `knowledge_navigator.py`
4. Add tests

### Adding New Data Sources
1. Create `connectors/source_connector.py`
2. Implement fetch logic
3. Add to ingestion pipeline

---

## 📞 Support

- **Issues**: Create GitHub issue
- **Documentation**: [Full docs](./README.md)
- **Azure Support**: [Azure Help](https://azure.microsoft.com/en-us/support/)

---

## 📄 License

HCLTech © 2024 - Enterprise Use

---

## 🎯 Next Steps

1. ✅ Deploy backend API
2. ✅ Connect frontend
3. ✅ Upload initial documents
4. ✅ Configure SharePoint sync
5. ✅ Test all end-to-end flows
6. ✅ Monitor performance
7. ✅ Gather user feedback
8. ✅ Iterate and improve

---

**Last Updated**: 2024-12
**Status**: Production Ready
