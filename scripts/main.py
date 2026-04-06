# backend/main.py
import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .models.schemas import (
    ChatRequest, ChatResponse,
    IngestResponse,
    SummaryRequest, SummaryResponse,
    OnboardingRequest, SearchRequest, HealthResponse,
)
from .main_copilot import get_answer
from .knowledge.ingestion import ingest_file, ingest_from_sharepoint
from .knowledge.azure_search_client import get_document_count, create_index_if_not_exists
from .agents.task_agent import summarize_content, generate_onboarding_checklist, get_recommendations
from .connectors.sharepoint_connector import fetch_sharepoint_documents
from .config import get_settings

settings = get_settings()

app = FastAPI(
    title="HCLTech Knowledge Navigator Agent",
    description="Autonomous enterprise knowledge assistant — Azure AI Search + Azure OpenAI + AI Foundry",
    version="2.0.0",
    docs_url="/docs",
)

origins = settings.cors_origins.split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "./data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ── Startup ───────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup():
    print("🚀 Knowledge Navigator starting up...")
    create_index_if_not_exists()


# ── Health ────────────────────────────────────────────────────────────────

@app.get("/api/health", response_model=HealthResponse)
async def health():
    count = get_document_count()
    return HealthResponse(
        status="ok",
        service="HCLTech Knowledge Navigator",
        search_index=settings.azure_search_index_name,
        documents_indexed=count,
        azure_services={
            "Azure AI Search": "connected" if settings.azure_search_endpoint else "not configured",
            "Azure OpenAI": "connected" if settings.azure_openai_endpoint else "not configured",
            "SharePoint": "configured" if os.getenv("SHAREPOINT_TENANT_ID") else "not configured",
        },
    )


# ── Core Chat (RAG) ────────────────────────────────────────────────────────

@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """
    Main conversational RAG endpoint.
    Retrieves from Azure AI Search, generates with Azure OpenAI GPT-4o.
    Supports multi-turn conversation via conversation_history.
    """
    try:
        return get_answer(
            user_query=req.query,
            conversation_history=req.conversation_history,
            enable_actions=req.enable_actions,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Document Ingestion ────────────────────────────────────────────────────

@app.post("/api/ingest", response_model=IngestResponse)
async def ingest_document(file: UploadFile = File(...)):
    """
    Upload a PDF, DOCX, or TXT file.
    File is chunked, embedded (Azure OpenAI), and indexed (Azure AI Search).
    """
    ALLOWED = {".pdf", ".docx", ".doc", ".txt", ".md"}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED:
        raise HTTPException(400, f"Unsupported file type '{ext}'. Allowed: {ALLOWED}")

    save_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        chunks = ingest_file(save_path, source_type="Upload")
    except Exception as e:
        raise HTTPException(500, f"Ingestion failed: {e}")

    return IngestResponse(
        message=f"✅ '{file.filename}' indexed successfully",
        chunks_indexed=chunks,
        document_id=file.filename,
        filename=file.filename,
    )


# ── SharePoint Sync ───────────────────────────────────────────────────────

@app.post("/api/sync-sharepoint")
async def sync_sharepoint(site_url: str = Query(default=None)):
    """
    Pull documents from SharePoint and index them into Azure AI Search.
    Configure SHAREPOINT_* env vars first.
    """
    try:
        docs = fetch_sharepoint_documents(site_url=site_url)
        if not docs:
            return {"message": "No documents found or SharePoint not configured", "indexed": 0}
        indexed = ingest_from_sharepoint(docs)
        return {"message": f"Synced {indexed} chunks from {len(docs)} SharePoint documents", "indexed": indexed}
    except Exception as e:
        raise HTTPException(500, str(e))


# ── Summarization ────────────────────────────────────────────────────────

@app.post("/api/summarize", response_model=SummaryResponse)
async def summarize(req: SummaryRequest):
    """
    Summarize any text: meeting transcript, document, or email thread.
    Returns structured JSON with summary, decisions, action items, follow-ups.
    """
    try:
        return summarize_content(req.content, req.summary_type)
    except Exception as e:
        raise HTTPException(500, str(e))


# ── Onboarding Checklist ──────────────────────────────────────────────────

@app.post("/api/onboarding-checklist")
async def onboarding_checklist(req: OnboardingRequest):
    """
    Generate role-specific onboarding checklist grounded in internal documentation.
    """
    try:
        checklist = generate_onboarding_checklist(req.role, req.department)
        return {"checklist": checklist, "role": req.role, "department": req.department}
    except Exception as e:
        raise HTTPException(500, str(e))


# ── Recommendations ────────────────────────────────────────────────────────

@app.get("/api/recommendations")
async def recommendations(query: str, current_docs: str = ""):
    """Get related document recommendations for a query."""
    try:
        current = current_docs.split(",") if current_docs else []
        recs = get_recommendations(query, current)
        return {"recommendations": recs}
    except Exception as e:
        raise HTTPException(500, str(e))
