# 🏆 HCLTech × Microsoft Knowledge Navigator Agent
### Internal Copilot — HCLTech Global Hackathon 2024

> **Challenge**: Knowledge Navigator Agent (Internal Copilot)
> **Stack**: Azure AI Search · Azure OpenAI · Azure AI Foundry · Microsoft Graph API · React
> **Category**: Enterprise Knowledge Hub · RAG · Internal Copilot · Azure OpenAI

---

## 🎯 What This Solves

Employees waste **2+ hours daily** searching across Teams messages, SharePoint files, Outlook emails, and project wikis. This agent **unifies all enterprise knowledge** into a single conversational interface — with source citations and contextual actions.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  Layer 1: React Chat UI                                      │
│  Chat · Document Upload · Summarizer · Onboarding Tool      │
└──────────────────────┬──────────────────────────────────────┘
                       │ REST API
┌──────────────────────▼──────────────────────────────────────┐
│  Layer 2: FastAPI + Azure AI Foundry Orchestration           │
│  Intent Classification · Context Memory · Action Routing     │
└──────┬──────────────────────┬───────────────────────────────┘
       │                      │
┌──────▼──────┐    ┌──────────▼────────┐    ┌─────────────────┐
│ Query Agent │    │ Retrieval Agent   │    │  Task Agent      │
│ (Intent     │    │ (Hybrid Search)   │    │  Meeting Summary │
│  classify)  │    │ Vector + Keyword  │    │  Onboarding Gen  │
└─────────────┘    │ + Semantic Rerank │    │  Recommendations │
                   └──────────┬────────┘    └─────────────────┘
                              │
┌─────────────────────────────▼──────────────────────────────┐
│  Layer 3: Azure AI Search (Hybrid RAG)                      │
│  BM25 Keyword · Vector Search · Semantic Reranking          │
└──────────────────────┬──────────────────────────────────────┘
                       │
          ┌────────────┼─────────────┐
    ┌─────▼─────┐ ┌───▼────┐ ┌──────▼──────┐
    │ SharePoint│ │ Upload │ │ Teams/Email │
    │ Connector │ │  Docs  │ │  Connector  │
    └───────────┘ └────────┘ └─────────────┘
```

---

## 📁 Project Structure

```
knowledge-navigator-azure/
├── backend/
│   ├── main.py                       ← FastAPI app (all endpoints)
│   ├── main_copilot.py               ← RAG orchestrator (AI Foundry style)
│   ├── config.py                     ← Settings (env vars)
│   ├── agents/
│   │   ├── query_agent.py            ← Intent classification (7 types)
│   │   ├── retrieval_agent.py        ← Azure AI Search hybrid search
│   │   └── task_agent.py             ← Summary, onboarding, actions
│   ├── knowledge/
│   │   ├── azure_search_client.py    ← Azure AI Search SDK wrapper
│   │   ├── azure_openai_client.py    ← Azure OpenAI (GPT-4o + embeddings)
│   │   └── ingestion.py              ← Document pipeline (PDF/DOCX → chunks → index)
│   ├── connectors/
│   │   └── sharepoint_connector.py  ← Microsoft Graph API connector
│   ├── models/schemas.py             ← Pydantic models
│   └── requirements.txt
├── frontend/
│   └── src/App.jsx                   ← Full React UI (dark enterprise theme)
├── infra/
│   └── setup_azure.sh               ← Azure CLI provisioning script
├── seed_data.py                     ← Create + index sample documents
└── README.md
```

---

## ⚡ Quick Start

### Option A: With Azure (Full Demo)

**Step 1: Provision Azure resources (one command)**
```bash
chmod +x infra/setup_azure.sh
./infra/setup_azure.sh
# ↑ Creates Azure AI Search + Azure OpenAI, writes .env automatically
```

**Step 2: Install backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Step 3: Seed knowledge base**
```bash
cd ..
python seed_data.py
# Indexes 6 sample HCLTech policy documents into Azure AI Search
```

**Step 4: Start backend**
```bash
uvicorn backend.main:app --reload --port 8000
# API docs: http://localhost:8000/docs
```

**Step 5: Start frontend**
```bash
cd frontend
npm install
npm run dev
# UI: http://localhost:3000
```

### Option B: Manual Azure Setup (if not using CLI script)

1. Create these resources in Azure Portal:
   - Azure AI Search (Standard tier — required for semantic search)
   - Azure OpenAI (deploy `gpt-4o` + `text-embedding-3-large`)
2. Copy `backend/.env.example` → `backend/.env`
3. Fill in your endpoints and keys
4. Run steps 2-5 above

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Service health + Azure connections + doc count |
| `POST` | `/api/chat` | **Main RAG chat** — hybrid search + GPT-4o |
| `POST` | `/api/ingest` | Upload PDF/DOCX → Azure AI Search index |
| `POST` | `/api/sync-sharepoint` | Pull & index SharePoint documents |
| `POST` | `/api/summarize` | Meeting/document/email summarization |
| `POST` | `/api/onboarding-checklist` | Role-specific onboarding plan |
| `GET` | `/api/recommendations` | Related document suggestions |

---

## 🔍 Why Azure AI Search (vs plain vector DB)

| Feature | ChromaDB | **Azure AI Search** |
|---------|----------|---------------------|
| Keyword search (BM25) | ❌ | ✅ |
| Vector search | ✅ | ✅ |
| **Semantic reranking** | ❌ | ✅ |
| **Hybrid search** | ❌ | ✅ |
| Enterprise scale | ❌ | ✅ |
| SharePoint/Teams connectors | ❌ | ✅ |
| Citation extraction | ❌ | ✅ |

---

## 🎤 Demo Script (5 Minutes)

**Minute 1** — Open the UI: *"This is HCLTech's AI Knowledge Navigator, connected to SharePoint, Teams, and internal policy docs."*

**Minute 2** — Ask: *"What is the remote work policy?"* → Show cited answer with Azure AI Search sources

**Minute 3** — Live upload a new PDF → *"Watch it become queryable in seconds"* → Ask about it immediately

**Minute 4** — Meeting Summarizer: paste a transcript → show structured notes with action items

**Minute 5** — Architecture walkthrough: *"Azure AI Search does hybrid keyword+vector+semantic reranking — this is why answers are better than simple chatbots."*

---

## 💡 Judge Q&A

| Question | Answer |
|----------|--------|
| **How is this better than ChatGPT?** | Grounded ONLY in HCLTech's internal data. Citations are real documents. No hallucination from public web. |
| **How does it stay updated?** | SharePoint connector auto-syncs. Upload endpoint accepts new docs in real-time. |
| **Is company data secure?** | Azure AI Search runs in HCLTech's Azure tenant. Documents stay in the org. Only text chunks go to Azure OpenAI (no raw files). |
| **Why Azure AI Search?** | Hybrid search (keyword + vector + semantic reranking) outperforms pure vector search by 30-40% on enterprise docs. |
| **What's next?** | Native integration with Teams bot, Copilot Studio embedding, Azure AD auth, automated SharePoint indexing pipeline. |

---

Built by **Rishav Raj** for HCLTech × Microsoft Hackathon 2024 🏆
