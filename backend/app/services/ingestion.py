# backend/app/services/ingestion.py
"""
Document Ingestion Pipeline:
  1. Load PDF / DOCX / TXT
  2. Split into chunks (800 tokens, 100 overlap)
  3. Generate embeddings via Azure OpenAI
  4. Index into Azure AI Search (with metadata)
"""
import os
import uuid
from typing import List
import pypdf
from docx import Document as DocxDocument

from app.connectors.azure_openai_client import generate_embeddings_batch
from app.connectors.azure_search_client import upload_documents, create_index_if_not_exists
from app.config import get_settings


# ── Text Extraction ────────────────────────────────────────────────────────

def extract_text_from_pdf(path: str) -> List[dict]:
    """Extract text page-by-page from a PDF."""
    pages = []
    with open(path, "rb") as f:
        reader = pypdf.PdfReader(f)
        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            if text.strip():
                pages.append({"text": text, "page": str(i + 1)})
    return pages


def extract_text_from_docx(path: str) -> List[dict]:
    """Extract text from a DOCX file as one block."""
    doc = DocxDocument(path)
    full_text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return [{"text": full_text, "page": "1"}]


def extract_text_from_txt(path: str) -> List[dict]:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return [{"text": f.read(), "page": "1"}]


def extract_text(path: str) -> List[dict]:
    ext = path.lower().rsplit(".", 1)[-1]
    if ext == "pdf":
        return extract_text_from_pdf(path)
    elif ext in ("docx", "doc"):
        return extract_text_from_docx(path)
    else:
        return extract_text_from_txt(path)


# ── Chunking ───────────────────────────────────────────────────────────────

def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> List[str]:
    """Split text into overlapping chunks by approximate word count."""
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return [c for c in chunks if len(c.strip()) > 50]


# ── Main Ingestion ─────────────────────────────────────────────────────────

def ingest_file(
    file_path: str,
    source_type: str = "Upload",
    source_url: str = "",
) -> int:
    """
    Full pipeline: extract → chunk → embed → index.
    Returns number of chunks successfully indexed.
    """
    settings = get_settings()
    print(f"📄 Loading: {os.path.basename(file_path)}")
    create_index_if_not_exists()

    pages = extract_text(file_path)
    filename = os.path.basename(file_path)
    title = os.path.splitext(filename)[0].replace("_", " ").replace("-", " ").title()

    # Build all chunks with metadata
    all_chunks = []
    for page_data in pages:
        raw_chunks = chunk_text(
            page_data["text"],
            chunk_size=settings.chunk_size,
            overlap=settings.chunk_overlap,
        )
        for chunk_text_content in raw_chunks:
            all_chunks.append({
                "text": chunk_text_content,
                "page": page_data["page"],
            })

    if not all_chunks:
        print(f"  ⚠️  No content extracted from {filename}")
        return 0

    print(f"  ✂️  Created {len(all_chunks)} chunks")

    # Generate embeddings in batches
    texts = [c["text"] for c in all_chunks]
    print(f"  🔮 Generating {len(texts)} embeddings via Azure OpenAI...")
    embeddings = generate_embeddings_batch(texts)

    # Build search documents
    search_docs = []
    for i, (chunk, embedding) in enumerate(zip(all_chunks, embeddings)):
        search_docs.append({
            "id": str(uuid.uuid4()),
            "title": title,
            "content": chunk["text"],
            "source_type": source_type,
            "source_url": source_url,
            "filename": filename,
            "page_number": chunk["page"],
            "last_modified": "",
            "content_vector": embedding,
        })

    # Upload to Azure AI Search
    indexed = upload_documents(search_docs)
    print(f"  ✅ Indexed {indexed}/{len(search_docs)} chunks into Azure AI Search")
    return indexed


def ingest_from_sharepoint(items: List[dict]) -> int:
    """
    Ingest documents already fetched from SharePoint/Teams.
    items: [{"title": ..., "content": ..., "url": ..., "modified": ...}]
    """
    settings = get_settings()
    create_index_if_not_exists()
    if not items:
        return 0

    texts = [item["content"] for item in items]
    embeddings = generate_embeddings_batch(texts)

    search_docs = []
    for item, embedding in zip(items, embeddings):
        for chunk in chunk_text(item["content"], chunk_size=settings.chunk_size, overlap=settings.chunk_overlap):
            emb = generate_embeddings_batch([chunk])[0]
            search_docs.append({
                "id": str(uuid.uuid4()),
                "title": item.get("title", "SharePoint Document"),
                "content": chunk,
                "source_type": item.get("source_type", "SharePoint"),
                "source_url": item.get("url", ""),
                "filename": item.get("title", ""),
                "page_number": "1",
                "last_modified": item.get("modified", ""),
                "content_vector": emb,
            })

    return upload_documents(search_docs)
