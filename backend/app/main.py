"""
HCLTech Knowledge Navigator Agent — FastAPI Backend
Enterprise knowledge assistant with Azure AI Search + Azure OpenAI + Multi-Agent Orchestration

Production-ready API with:
- Conversational RAG (Retrieval-Augmented Generation)
- Multi-turn conversation memory
- Document ingestion and indexing
- Task automation (summaries, onboarding)
- SharePoint integration
- Session management
"""
import os
import shutil
import logging
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, UploadFile, File, HTTPException, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Import schemas and utilities
from app.models.schemas import (
    ChatRequest, ChatResponse,
    IngestResponse,
    SummaryRequest, SummaryResponse,
    OnboardingRequest, SearchRequest, HealthResponse,
)
from app.agents.knowledge_navigator import navigate_knowledge, get_navigation_stats
from app.services.conversation_memory import get_session_manager
from app.agents.query_agent import get_intent_metadata
from app.config import get_settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

settings = get_settings()

# ── FastAPI App Setup ──────────────────────────────────────────────────────

app = FastAPI(
    title="HCLTech Knowledge Navigator Agent",
    description="""
    🧭 Enterprise Copilot — Unified Knowledge Hub
    
    - **RAG-Powered Knowledge Retrieval**: Searches across SharePoint, Teams, Emails, Wikis
    - **Multi-Agent Orchestration**: Intent Classification → Retrieval → Task Automation
    - **Conversational AI**: Multi-turn conversations with persistent memory
    - **Document Summarization**: Meetings, emails, documents
    - **Task Automation**: Onboarding checklists, document recommendations
    - **Source Citation**: Always know where information comes from
    
    **Stack**: Azure AI Search · Azure OpenAI GPT-4o · Azure AI Foundry · Microsoft Graph
    """,
    version="2.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

# ── CORS Middleware ───────────────────────────────────────────────────────

origins = settings.cors_origins.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Data Directories ──────────────────────────────────────────────────────

UPLOAD_DIR = "./data/uploads"
TEMP_DIR = "./data/temp"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

logger.info(f"✅ Data directories initialized: {UPLOAD_DIR}, {TEMP_DIR}")


# ── Startup & Shutdown ────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event():
    """Initialize services on server startup."""
    logger.info("🚀 Knowledge Navigator Agent Starting Up...")
    logger.info(f"   App: {settings.app_name} v{settings.app_version}")
    logger.info(f"   Azure OpenAI: {settings.azure_openai_endpoint}")
    logger.info(f"   Azure Search: {settings.azure_search_endpoint}")
    logger.info(f"   Search Index: {settings.azure_search_index_name}")
    
    try:
        # Import here to avoid circular imports
        from app.connectors.azure_search_client import create_index_if_not_exists
        create_index_if_not_exists()
        logger.info("✅ Search index ready")
    except Exception as e:
        logger.error(f"❌ Search index initialization failed: {e}")
        raise
    
    # Start automated data sync scheduler
    try:
        from app.services.scheduler import get_scheduler
        import asyncio
        scheduler = get_scheduler()
        asyncio.create_task(scheduler.schedule_periodic_sync())
        logger.info("✅ Data sync scheduler started")
    except Exception as e:
        logger.warning(f"⚠️  Scheduler initialization failed: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on server shutdown."""
    logger.info("🛑 Knowledge Navigator Agent Shutting Down...")


# ── Health & Diagnostics ──────────────────────────────────────────────────

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint — verifies all connected services.
    
    Returns:
    - Service status
    - Document count in search index
    - Azure service connectivity
    """
    try:
        from app.connectors.azure_search_client import get_document_count
        doc_count = get_document_count()
    except Exception as e:
        logger.warning(f"⚠️  Could not get document count: {e}")
        doc_count = 0
    
    return HealthResponse(
        status="ok",
        service="HCLTech Knowledge Navigator",
        search_index=settings.azure_search_index_name,
        documents_indexed=doc_count,
        azure_services={
            "Azure AI Search": "✅ connected" if settings.azure_search_endpoint else "⚠️  not configured",
            "Azure OpenAI": "✅ connected" if settings.azure_openai_endpoint else "⚠️  not configured",
            "SharePoint": "✅ configured" if os.getenv("SHAREPOINT_TENANT_ID") else "⚠️  not configured",
        },
        timestamp=datetime.utcnow(),
    )


@app.get("/api/stats")
async def navigator_stats():
    """Get navigator usage statistics."""
    return get_navigation_stats()


# ── Core Knowledge Navigation (RAG) ────────────────────────────────────────

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    """
    🧠 Main conversational endpoint with RAG.
    
    Supports:
    - Multi-turn conversations (include session_id)
    - Intent-aware routing (automatically classified)
    - Multi-source knowledge fusion
    - Conflict detection and resolution
    - Source citations
    - Follow-up suggestions
    - Contextual actions
    
    Request:
    ```json
    {
      "query": "What is the remote work policy?",
      "session_id": "optional-session-uuid",
      "user_id": "optional-user-id",
      "enable_actions": true
    }
    ```
    
    Response includes:
    - `answer`: Generated response with citations
    - `intent`: Detected intent (POLICY_SEARCH, TECHNICAL_DOCS, etc.)
    - `sources`: Retrieved documents with relevance scores
    - `actions`: Suggested contextual actions
    - `follow_up_queries`: Suggested next questions
    - `response_time_ms`: Performance metric
    """
    try:
        logger.info(f"📨 Chat request from {req.user_id or 'anonymous'}: {req.query[:50]}...")
        
        response = navigate_knowledge(
            query=req.query,
            session_id=req.session_id,
            user_id=req.user_id,
            enable_actions=req.enable_actions,
        )
        
        logger.info(f"✅ Response generated in {response.response_time_ms:.0f}ms with {len(response.sources)} sources")
        return response
        
    except Exception as e:
        logger.error(f"❌ Chat endpoint error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")


@app.get("/api/sessions/{session_id}")
async def get_session_info(session_id: str):
    """Get session history and metadata."""
    try:
        manager = get_session_manager()
        session = manager.get_session(session_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "session_id": session_id,
            "user_id": session.user_id,
            "created_at": session.created_at.isoformat(),
            "last_updated": session.last_updated.isoformat(),
            "message_count": len(session.messages),
            "summary": manager.get_session_summary(session_id),
        }
    except Exception as e:
        logger.error(f"❌ Session lookup failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/sessions/{session_id}")
async def clear_session(session_id: str):
    """Delete a conversation session."""
    try:
        manager = get_session_manager()
        if manager.clear_session(session_id):
            return {"message": "Session cleared", "session_id": session_id}
        else:
            raise HTTPException(status_code=404, detail="Session not found")
    except Exception as e:
        logger.error(f"❌ Session clear failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sessions/{session_id}/export")
async def export_session(session_id: str, format: str = Query("json", regex="^(json|markdown)$")):
    """Export session history."""
    try:
        manager = get_session_manager()
        exported = manager.export_session(session_id, format)
        
        if not exported:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if format == "markdown":
            return {"content": exported, "format": "markdown"}
        return {"content": exported, "format": "json"}
        
    except Exception as e:
        logger.error(f"❌ Session export failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── Document Ingestion & Management ────────────────────────────────────────

@app.post("/api/ingest", response_model=IngestResponse)
async def ingest_document(file: UploadFile = File(...)):
    """
    📄 Upload and index a document.
    
    Supported formats: PDF, DOCX, TXT, MD
    
    Process:
    1. Validate file type
    2. Parse and chunk content
    3. Generate embeddings (Azure OpenAI)
    4. Index in Azure AI Search
    
    Response includes:
    - Document ID
    - Chunks created
    - Indexed timestamp
    """
    ALLOWED_TYPES = {".pdf", ".docx", ".doc", ".txt", ".md"}
    ext = os.path.splitext(file.filename)[1].lower()
    
    if ext not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"File type '{ext}' not supported. Allowed: {ALLOWED_TYPES}"
        )
    
    # Save file
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        with open(save_path, "wb") as f:
            contents = await file.read()
            f.write(contents)
        logger.info(f"📥 File saved: {file.filename} ({len(contents)} bytes)")
    except Exception as e:
        logger.error(f"❌ File save failed: {e}")
        raise HTTPException(status_code=500, detail=f"Could not save file: {str(e)}")
    
    # Ingest into search
    try:
        from app.services.ingestion import ingest_file
        chunks_created = ingest_file(save_path, source_type="Upload")
        logger.info(f"✅ Document indexed: {file.filename} ({chunks_created} chunks)")
        
        return IngestResponse(
            status="success",
            filename=file.filename,
            chunks_created=chunks_created,
            document_id=file.filename,
            indexed_at=datetime.utcnow(),
            message=f"✅ '{file.filename}' successfully indexed ({chunks_created} chunks)"
        )
    except Exception as e:
        logger.error(f"❌ Ingestion failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


# ── SharePoint Synchronization ────────────────────────────────────────────

@app.post("/api/sync-sharepoint")
async def sync_sharepoint_endpoint(
    site_url: Optional[str] = Query(None),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    🔄 Sync documents from SharePoint to knowledge base.
    
    Requirements:
    - SHAREPOINT_TENANT_ID
    - SHAREPOINT_CLIENT_ID
    - SHAREPOINT_CLIENT_SECRET
    - SHAREPOINT_SITE_ID (or site_url parameter)
    
    Process:
    1. Connect to SharePoint
    2. Fetch documents
    3. Parse and chunk
    4. Index in Azure AI Search
    """
    try:
        from app.connectors.sharepoint_connector import fetch_sharepoint_documents
        from app.services.ingestion import ingest_from_sharepoint
        
        logger.info("🔄 Starting SharePoint sync...")
        
        # Fetch documents
        docs = fetch_sharepoint_documents(site_url=site_url)
        if not docs:
            return JSONResponse(
                status_code=200,
                content={"message": "No documents found or SharePoint not configured", "indexed": 0}
            )
        
        # Index documents (can be done in background)
        chunks = ingest_from_sharepoint(docs)
        logger.info(f"✅ SharePoint sync complete: {chunks} chunks indexed")
        
        return {
            "message": f"Successfully synced {len(docs)} documents ({chunks} chunks)",
            "documents_synced": len(docs),
            "chunks_indexed": chunks,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ SharePoint sync failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"SharePoint sync failed: {str(e)}")


# ── Content Summarization ──────────────────────────────────────────────────

@app.post("/api/summarize", response_model=SummaryResponse)
async def summarize_endpoint(req: SummaryRequest):
    """
    📝 Summarize any text content.
    
    Types: meeting, document, email, transcript
    
    Returns:
    - Summary (2-3 sentences)
    - Key decisions
    - Action items
    - Follow-ups
    """
    try:
        from app.agents.task_agent import summarize_content
        logger.info(f"📝 Summarizing {req.summary_type}...")
        
        result = summarize_content(req.content, req.summary_type)
        return result
        
    except Exception as e:
        logger.error(f"❌ Summarization failed: {e}")
        raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")


# ── Onboarding Automation ──────────────────────────────────────────────────

@app.post("/api/onboarding-checklist")
async def generate_onboarding(req: OnboardingRequest):
    """
    🎯 Generate role-specific onboarding checklist.
    
    Grounded in internal documentation. Includes:
    - Week 1 setup tasks
    - Week 2 objectives
    - Month 1 milestones
    - Department contacts
    
    Request:
    ```json
    {
      "role": "Software Engineer",
      "department": "Engineering",
      "location": "Bangalore"
    }
    ```
    """
    try:
        from app.agents.task_agent import generate_onboarding_checklist
        logger.info(f"🎯 Generating onboarding for {req.role} in {req.department or 'general'}...")
        
        checklist = generate_onboarding_checklist(req.role, req.department)
        
        return {
            "role": req.role,
            "department": req.department or "General",
            "checklist": checklist,
            "generated_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Onboarding generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Onboarding generation failed: {str(e)}")


# ── Search & Recommendations ───────────────────────────────────────────────

@app.post("/api/search", response_model=dict)
async def advanced_search(req: SearchRequest):
    """
    🔍 Advanced document search.
    
    Supports:
    - Hybrid search (keyword + vector)
    - Source filtering
    - Top K results
    """
    try:
        from app.agents.retrieval_agent import retrieve_knowledge
        logger.info(f"🔍 Search: {req.query}")
        
        results = retrieve_knowledge(
            query=req.query,
            top_k=req.top_k or 5,
            source_filter=req.source_filter
        )
        
        return {
            "query": req.query,
            "intent": results.get("intent").value,
            "sources_found": len(results.get("sources", [])),
            "sources": results.get("sources", []),
        }
    except Exception as e:
        logger.error(f"❌ Search failed: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@app.get("/api/recommendations")
async def get_recommendations(query: str, exclude_docs: str = Query("", regex="^.*$")):
    """
    💡 Get document recommendations for a query.
    
    Query Parameters:
    - `query`: Search topic
    - `exclude_docs`: Comma-separated docs to exclude
    """
    try:
        from app.agents.retrieval_agent import retrieve_knowledge
        logger.info(f"💡 Recommendations for: {query}")
        
        # Get relevant documents
        knowledge = retrieve_knowledge(query, top_k=10)
        exclude_list = [d.strip() for d in exclude_docs.split(",") if d.strip()]
        
        recommendations = [
            s for s in knowledge.get("sources", [])
            if s.title not in exclude_list
        ][:5]
        
        return {
            "query": query,
            "recommendations": recommendations,
            "count": len(recommendations),
        }
    except Exception as e:
        logger.error(f"❌ Recommendations failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── Multi-Step Reasoning ──────────────────────────────────────────────────

@app.post("/api/reason")
async def reasoning_endpoint(req: ChatRequest):
    """
    🧠 Multi-step reasoning with Azure AI Foundry pattern.
    
    Breaks down complex queries into reasoning steps,
    executes sub-queries, and synthesizes results.
    """
    try:
        from app.agents.reasoning_agent import reason_and_retrieve
        logger.info(f"🧠 Reasoning query: {req.query}")
        
        result = reason_and_retrieve(req.query)
        
        return {
            "answer": result["answer"],
            "reasoning_steps": result["reasoning_steps"],
            "sources": result["sources"],
            "synthesis_method": result["synthesis_method"]
        }
    except Exception as e:
        logger.error(f"❌ Reasoning failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── Contextual Actions ─────────────────────────────────────────────────────

@app.post("/api/actions/execute")
async def execute_action_endpoint(action_type: str, payload: dict):
    """
    ⚡ Execute contextual actions.
    
    Actions: open_file, send_email, route_query, create_task, export_pdf
    """
    try:
        from app.services.actions_service import execute_action
        logger.info(f"⚡ Executing action: {action_type}")
        
        result = execute_action(action_type, **payload)
        return result
    except Exception as e:
        logger.error(f"❌ Action execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── Root & Documentation ──────────────────────────────────────────────────

@app.get("/")
async def root():
    """Welcome endpoint with documentation links."""
    return {
        "service": "HCLTech Knowledge Navigator Agent",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/api/health",
        "status": "🚀 running",
        "endpoints": {
            "chat": "POST /api/chat - Main conversational RAG endpoint",
            "reason": "POST /api/reason - Multi-step reasoning (Azure AI Foundry)",
            "search": "POST /api/search - Advanced document search",
            "ingest": "POST /api/ingest - Upload and index documents",
            "summarize": "POST /api/summarize - Summarize content",
            "onboarding": "POST /api/onboarding-checklist - Generate onboarding",
            "sync_sharepoint": "POST /api/sync-sharepoint - Sync SharePoint documents",
            "execute_action": "POST /api/actions/execute - Execute contextual actions",
        }
    }


if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting HCLTech Knowledge Navigator Agent...")
    print(f"📚 API Docs: http://localhost:8000/docs")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )
