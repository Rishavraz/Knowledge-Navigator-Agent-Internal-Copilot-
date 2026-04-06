# 🧭 Knowledge Navigator Agent - System Architecture & Usage Guide

## Table of Contents
1. [System Architecture](#-system-architecture)
2. [Component Overview](#-component-overview)
3. [Data Flow](#-data-flow)
4. [Usage Examples](#-usage-examples)
5. [API Reference](#-api-reference)
6. [Best Practices](#-best-practices)

---

## 🏗️ System Architecture

### High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    React Frontend (App.jsx)                             │
│  - Chat Interface  - Document Upload  - Session Management             │
└────────────────────────┬────────────────────────────────────────────────┘
                         │ REST API (HTTP/JSON)
┌────────────────────────▼────────────────────────────────────────────────┐
│                   FastAPI Backend (api_main.py)                         │
│  - Request Validation  - Response Formatting  - Error Handling          │
└─┬────────┬────────────┬────────────┬────────────┬─────────────┬────────┘
  │        │            │            │            │             │
  ▼        ▼            ▼            ▼            ▼             ▼
┌──────────────────────────────────────────────────────────────────────────┐
│            Multi-Agent Orchestration Layer (knowledge_navigator.py)      │
├──────────────────────────────────────────────────────────────────────────┤
│ ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────────┐  │
│ │ Query Agent     │  │ Conversation    │  │ Response Generator      │  │
│ │ ────────────    │  │ Memory          │  │ ────────────────────    │  │
│ │ - Intent        │  │ ────────────    │  │ - LLM synthesis         │  │
│ │ Classification  │  │ - Session mgmt  │  │ - Multi-source fusion   │  │
│ │ - Query         │  │ - Context       │  │ - Citation generation   │  │
│ │   normalization │  │   retrieval     │  │ - Conflict resolution   │  │
│ └─────────────────┘  └─────────────────┘  └─────────────────────────┘  │
└──────────┬──────────────────────┬──────────────────────────────┬────────┘
           │                      │                              │
           ▼                      ▼                              ▼
┌──────────────────────┐ ┌──────────────────────┐ ┌──────────────────────┐
│ Retrieval Agent      │ │ Task Agent           │ │ Action Suggester     │
│ ────────────────────ㄴ │ ────────────────────┐ │ ────────────────────┐ │
│ - Hybrid search      │ │ - Summarization     │ │ - Context actions   │ │
│ - Vector retrieval   │ │ - Onboarding gen    │ │ - Link generation   │ │
│ - Keyword matching   │ │ - Template filling  │ │ - Follow-ups        │ │
│ - Reranking          │ │ - Recommendations   │ │ - Contact routes    │ │
└─────────────┬────────┘ └──────────────────────┘ └──────────────────────┘
              │
              ▼
        ┌──────────────────────────────────────────────────────┐
        │   Azure AI Search (Hybrid RAG Layer)                 │
        ├──────────────────────────────────────────────────────┤
        │ - BM25 Keyword Search                                │
        │ - Vector Search (text-embedding-3-large)             │
        │ - Semantic Reranking                                 │
        │ - Document Indexing                                  │
        │ - Metadata Filtering                                 │
        └──────────────────────────────────────────────────────┘
              ▲              ▲              ▲
              │              │              │
        ┌─────┴───────┬─────┴────────┬─────┴────────┐
        │             │              │              │
        ▼             ▼              ▼              ▼
    ┌────────┐  ┌────────┐  ┌──────────┐  ┌──────────┐
    │SharePt.│  │  Email │  │  Teams   │  │ Uploads  │
    │Docs    │  │Archive │  │Messages  │  │Documents │
    └────────┘  └────────┘  └──────────┘  └──────────┘
       ▲            ▲             ▲            ▲
       └────────────┴─────────────┴────────────┘
              Azure Services Layer
     (SharePoint, Exchange, Teams, Storage)
```

### Component Stack

| Layer | Components | Technology |
|-------|------------|------------|
| **Presentation** | React Chat UI | React 18, Axios, Real-time updates |
| **API Gateway** | FastAPI | Python 3.10+, Pydantic, CORS |
| **Orchestration** | Knowledge Navigator | Multi-agent routing, session mgmt |
| **Intelligence** | Query Agent, Retrieval Agent, Task Agent | Intent classification, RAG, LLM |
| **Search** | Azure AI Search | Hybrid search, semantic reranking |
| **LLM** | Azure OpenAI | GPT-4o, embeddings, completions |
| **Data Sources** | SharePoint, Email, Teams, Uploads | Microsoft Graph, connectors |

---

## 🧩 Component Overview

### 1. **Query Agent** (`query_agent.py`)
**Purpose**: Intent classification and query routing

**Capabilities**:
- Classifies user queries into 7 intent types
- Routes to appropriate handlers
- Provides UI metadata (icons, colors, labels)

**Intent Types**:
```
- POLICY_SEARCH        → HR policies, benefits, compliance
- TECHNICAL_DOCS       → Engineering, architecture, tools
- SUMMARY_REQUEST      → Meeting/document summaries
- TASK_AUTOMATION      → Checklist generation, artifacts
- ONBOARDING_REQUEST   → New employee setup
- RECOMMENDATION_REQUEST → Document recommendations
- GENERAL_KNOWLEDGE    → Company info, culture, people
```

**Key Functions**:
```python
classify_intent(query)          # → IntentType
route_to_agent(intent)          # → "retrieval_agent" | "task_agent"
get_intent_metadata(intent)     # → {icon, color, label, description}
```

---

### 2. **Retrieval Agent** (`retrieval_agent.py`)
**Purpose**: Knowledge retrieval from Azure AI Search

**Capabilities**:
- Hybrid search (BM25 keyword + vector embeddings)
- Top-K result ranking
- Source deduplication
- Multi-source conflict detection
- Relevance scoring

**Key Functions**:
```python
retrieve_knowledge(query, top_k=5, source_filter=None)
# Returns:
# {
#   "intent": IntentType,
#   "context": "Full context string",
#   "sources": [Source, Source, ...],
#   "has_conflict": bool
# }
```

**Example Output**:
```json
{
  "intent": "POLICY_SEARCH",
  "context": "[Source: HR Policies | Type: Document | Page: 3]...",
  "sources": [
    {
      "id": "doc-123",
      "title": "Remote Work Policy 2024",
      "source_type": "SharePoint",
      "relevance_score": 0.98,
      "last_modified": "2024-01-15"
    }
  ],
  "has_conflict": false
}
```

---

### 3. **Conversation Memory** (`conversation_memory.py`)
**Purpose**: Multi-turn conversation state management

**Capabilities**:
- Session creation and lifecycle management
- Message history storage
- Context building for multi-turn RAG
- Session export (JSON/Markdown)
- Automatic cleanup of old sessions

**Key Functions**:
```python
manager = get_session_manager()

session_id = manager.create_session(user_id="user123")
manager.add_message(session_id, "user", "What is X?", intent, sources)
manager.add_message(session_id, "assistant", "X is...", intent, sources)

history = manager.get_formatted_history(session_id, max_turns=3)
summary = manager.get_session_summary(session_id)
exported = manager.export_session(session_id, format="markdown")
```

---

### 4. **Knowledge Navigator** (`knowledge_navigator.py`)
**Purpose**: Main orchestration engine - ties all agents together

**Core Function**:
```python
response = navigate_knowledge(
    query="What is the remote work policy?",
    session_id=None,              # Auto-created if not provided
    user_id="user123",
    enable_actions=True
)
```

**Response Structure**:
```python
ChatResponse(
    answer: str,                           # Main response with citations
    intent: IntentType,                    # Detected intent
    sources: List[Source],                 # Retrieved documents
    actions: List[Dict],                   # Suggested actions
    follow_up_queries: List[str],         # Follow-up questions
    has_conflict: bool,                    # Conflict detected?
    tokens_used: int,                      # Token estimate
    response_time_ms: float               # Performance metric
)
```

**Processing Pipeline**:
1. Classify intent
2. Create/retrieve session
3. Build conversation context
4. Retrieve relevant knowledge
5. Handle conflicts (if detected)
6. Generate grounded response
7. Suggest follow-ups
8. Generate actions
9. Save to conversation memory
10. Return response

---

### 5. **Azure OpenAI Client** (`azure_openai_client.py`)
**Purpose**: Azure OpenAI wrapper for chat and embeddings

**Key Functions**:
```python
generate_embedding(text: str) → List[float]
generate_embeddings_batch(texts: List[str]) → List[List[float]]
chat_completion(system_prompt, messages, temperature, max_tokens) → str
```

**Models Used**:
- **Chat**: `gpt-4o` (latest multimodal model)
- **Embeddings**: `text-embedding-3-large` (3072 dimensions)

---

### 6. **Azure Search Client** (`azure_search_client.py`)
**Purpose**: Azure AI Search integration

**Capabilities**:
- Index creation with vector + semantic search
- Document ingestion and chunking
- Hybrid search orchestration
- Metadata filtering

**Key Functions**:
```python
create_index_if_not_exists()
hybrid_search(query, query_vector, top_k, source_filter)
ingest_documents(docs, embeddings)
```

---

## 🔄 Data Flow

### Chat Request Flow

```
User Query
    ↓
Frontend (React)
    ├─ Validates input
    └─ Sends HTTP POST
         ↓
API Endpoint (/api/chat)
    ├─ Validates request schema
    └─ Calls navigate_knowledge()
         ↓
Query Agent
    ├─ Classify intent
    └─ Route to handler
         ↓
    Intent: POLICY_SEARCH
    ├─ Should retrieve? YES
    └─ Call Retrieval Agent
         ↓
Retrieval Agent
    ├─ Embed query (Azure OpenAI)
    ├─ Hybrid search (Azure AI Search)
    ├─ Deduplicate results
    ├─ Detect conflicts
    └─ Return ranked sources
         ↓
Conversation Memory
    ├─ Load session history
    ├─ Build context memo
    └─ Format for LLM
         ↓
Response Generation
    ├─ Build system prompt
    ├─ Include context + history
    ├─ Conflict resolution (if needed)
    └─ Generate with GPT-4o
         ↓
Follow-up Suggestions
    ├─ Generate 2-3 suggestions
    └─ Based on response + intent
         ↓
Action Suggestions
    ├─ Route-based actions
    ├─ Source-based links
    └─ Contact suggestions
         ↓
Save to Memory
    ├─ Store user message
    ├─ Store assistant response
    └─ Update session timestamp
         ↓
Format Response
    ├─ ChatResponse schema
    ├─ Calculate metrics
    └─ Include all context
         ↓
Return to Frontend
    ├─ JSON response
    └─ Display to user
```

### Document Ingestion Flow

```
User Uploads PDF
    ↓
API Endpoint (/api/ingest)
    ├─ Validate file type
    └─ Save to disk
         ↓
Ingestion Pipeline
    ├─ Parse PDF (pypdf)
    ├─ Extract text
    └─ Split into chunks (1024 chars)
         ↓
Embedding Generation
    ├─ Batch embedding (16 at a time)
    ├─ Azure OpenAI embeddings
    └─ 3072-dimensional vectors
         ↓
Azure AI Search
    ├─ Create document records
    ├─ Index vectors
    ├─ Index metadata
    └─ Make searchable
         ↓
Confirmation
    └─ Return status + chunk count
```

---

## 💬 Usage Examples

### Example 1: Policy Question (Multi-source)

**User Query**:
```
"What is the remote work policy?"
```

**Processing**:
```python
1. Intent Detection → POLICY_SEARCH
2. Need Retrieval? → YES
3. Search Query → "remote work policy benefits hybrid"
4. Results → [Doc1: HR Policy, Doc2: Manager Guide, Doc3: FAQ]
5. Conflict Detection → No (all source agree)
6. Response Generation → Multi-document synthesis with citations
7. Follow-ups → 
   - "What about relocation for remote employees?"
   - "How does remote work affect benefits?"
8. Actions → 
   - Contact HR
   - Download full policy
```

**Response Structure**:
```json
{
  "answer": "**Remote Work Policy 2024**\n\nOur company allows...\n\n📎 Sources: HR Policy (Jan 2024), Remote Work FAQ",
  "intent": "POLICY_SEARCH",
  "sources": [
    {
      "title": "Remote Work Policy 2024",
      "relevance_score": 0.98,
      "source_type": "SharePoint",
      "url": "https://..."
    }
  ],
  "actions": [
    {"action": "Contact HR", "type": "contact"},
    {"action": "Download Policy", "type": "document"}
  ],
  "follow_up_queries": [
    "What about equipment allowances?",
    "How do I apply for remote status?"
  ]
}
```

---

### Example 2: Onboarding Automation

**User Query**:
```
"Generate onboarding checklist for Software Engineer"
```

**Processing**:
```python
1. Intent Detection → ONBOARDING_REQUEST
2. Need Retrieval? → YES (for context)
3. Search → "onboarding new employee software engineer week 1"
4. Retrieve → Documentation about first-day setup, tools, etc.
5. Generation → Use task_agent to create structured checklist
6. Format → Markdown with weekly phases
7. Actions → Download as PDF
```

**Generated Checklist**:
```markdown
# Onboarding Checklist: Software Engineer

## Week 1: Setup & Orientation
- [ ] Receive laptop and equipment
- [ ] Setup development environment
- [ ] HCLTech Email account active
- [ ] Access to GitHub repositories
- [ ] Meet team leads

## Week 2: Technical Onboarding
- [ ] Complete dev setup guide
- [ ] Deploy first change
- [ ] Review code standards
- [ ] Setup monitoring access

## Month 1: Project Integration
- [ ] Assigned to project team
- [ ] Review system architecture
- [ ] Contribute to first feature
- [ ] Request mentor/buddy
```

---

### Example 3: Multi-turn Conversation

**Turn 1**:
```json
{
  "query": "What benefits do we offer?",
  "session_id": null
}
```
→ Session ID generated, benefits retrieved

**Turn 2**:
```json
{
  "query": "What about health insurance?",
  "session_id": "abc-123-def"
}
```
→ Uses previous context, narrows down to health insurance

**Turn 3**:
```json
{
  "query": "Can my spouse be covered?",
  "session_id": "abc-123-def"
}
```
→ Maintains context from turns 1-2, answers about spouse coverage

---

## 📡 API Reference

### POST /api/chat
**Multi-turn conversational RAG**

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the remote work policy?",
    "session_id": "optional-uuid",
    "user_id": "user123",
    "enable_actions": true
  }'
```

**Response**: `ChatResponse` with answer, sources, actions, follow-ups

---

### POST /api/ingest
**Upload and index documents**

```bash
curl -X POST "http://localhost:8000/api/ingest" \
  -F "file=@policy_document.pdf"
```

**Response**:
```json
{
  "status": "success",
  "filename": "policy_document.pdf",
  "chunks_created": 15,
  "document_id": "policy_document.pdf",
  "indexed_at": "2024-01-15T10:30:00"
}
```

---

### POST /api/summarize
**Summarize content**

```bash
curl -X POST "http://localhost:8000/api/summarize" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Meeting transcript here...",
    "summary_type": "meeting"
  }'
```

**Response**:
```json
{
  "summary": "Team discussed Q1 roadmap and decided to prioritize...",
  "key_decisions": ["Focus on feature X", "Extend deadline for Y"],
  "action_items": ["[Alice] Design system", "[Bob] Implement API"],
  "follow_ups": ["Share design specs"]
}
```

---

### POST /api/onboarding-checklist
**Generate role-specific onboarding**

```bash
curl -X POST "http://localhost:8000/api/onboarding-checklist" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "Product Manager",
    "department": "Product",
    "location": "Bangalore"
  }'
```

---

### GET /api/stats
**System statistics**

```bash
curl "http://localhost:8000/api/stats"
```

**Response**:
```json
{
  "active_sessions": 42,
  "total_messages": 256,
  "intent_distribution": {
    "POLICY_SEARCH": 89,
    "TECHNICAL_DOCS": 45,
    "GENERAL_KNOWLEDGE": 122
  }
}
```

---

## ✅ Best Practices

### 1. Query Formulation
```
❌ Bad:  "help"
✅ Good: "How do I request time off for vacation?"

❌ Bad:  "remote policy question"
✅ Good: "What is the remote work policy and its eligibility criteria?"
```

### 2. Session Management
```python
# Create persistent session for user
session_id = "user-123-session"

# Maintain context across turns
responses = []
for query in user_queries:
    response = navigate_knowledge(
        query=query,
        session_id=session_id,
        user_id="user123"
    )
    responses.append(response)

# Export session for records
export = manager.export_session(session_id, format="markdown")
```

### 3. Document Organization
```
✅ DO:
- Use clear, descriptive titles
- Maintain version numbers
- Include modification dates
- Use consistent formatting

❌ DON'T:
- Upload duplicate content
- Use generic filenames
- Leave documents outdated
- Mix formats inconsistently
```

### 4. Handling Conflicts
```python
# System automatically detects when multiple
# sources have different information

if response.has_conflict:
    # This response includes conflict resolution
    # with citations for each source
    print(response.answer)
    # ⚠️ CONFLICT DETECTED:
    # - Source A says: ...
    # - Source B says: ...
```

### 5. Error Handling
```python
try:
    response = navigate_knowledge(query=user_query)
except HTTPException as e:
    logger.error(f"API error: {e.status_code} - {e.detail}")
    # Gracefully degrade or prompt user
except Exception as e:
    logger.error(f"Unexpected error: {e}", exc_info=True)
    # Show generic error to user
```

---

## 🔍 Performance Optimization

### Token Usage
- Average query: 200-500 tokens
- Response generation: 300-1000 tokens
- Embeddings: 10-100 tokens per document chunk

### Response Times
- Intent classification: ~100ms
- Embedding generation: ~200ms
- Search retrieval: ~150ms
- LLM generation: ~2000-4000ms
- **Total average: ~2.5-4.5 seconds**

### Optimization Tips
1. Use `top_k=3` for simple queries (faster)
2. Disable semantic reranking for large volumes
3. Cache embedding vectors
4. Pre-process frequently asked questions

---

**Document Version**: 2.0
**Last Updated**: December 2024
**Status**: Active
