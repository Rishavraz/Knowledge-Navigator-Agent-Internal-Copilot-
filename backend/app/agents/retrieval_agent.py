# backend/app/agents/retrieval_agent.py
"""
Retrieval Agent — Azure AI Search Hybrid Search (RAG core):
  1. Embed user query via Azure OpenAI
  2. Run hybrid search (BM25 keyword + vector + semantic reranking)
  3. Resolve knowledge conflicts between sources
  4. Return ranked, deduplicated context + source metadata
"""
from typing import List, Optional
from app.connectors.azure_openai_client import generate_embedding, chat_completion
from app.connectors.azure_search_client import hybrid_search
from app.models.schemas import Source
from app.agents.query_agent import classify_intent
from app.config import get_settings

CONFLICT_RESOLUTION_PROMPT = """You are reviewing multiple document excerpts that may contain conflicting information.

Sources:
{sources}

User Question: {query}

If sources conflict (e.g., different policy dates or values), explicitly note the conflict and cite each source.
If sources agree, synthesize a clear unified answer.
Be specific about which document each fact comes from."""


def retrieve_knowledge(
    query: str,
    top_k: int = None,
    source_filter: Optional[str] = None,
) -> dict:
    """
    Full retrieval pipeline:
    - Embed query → hybrid search → score + deduplicate → return
    """
    settings = get_settings()
    k = top_k or settings.top_k_results
    intent = classify_intent(query)

    # Step 1: Embed the query
    query_vector = generate_embedding(query)

    # Step 2: Azure AI Search hybrid search
    raw_results = hybrid_search(
        query=query,
        query_vector=query_vector,
        top_k=k,
        source_filter=source_filter,
    )

    if not raw_results:
        return {
            "intent": intent,
            "context": "",
            "sources": [],
            "has_conflict": False,
        }

    # Step 3: Build context and source objects
    context_parts = []
    sources = []
    seen_content = set()

    for r in raw_results:
        # Deduplicate near-identical content
        content_key = r["content"][:100]
        if content_key in seen_content:
            continue
        seen_content.add(content_key)

        context_parts.append(
            f"[Source: {r['filename'] or r['title']} | Type: {r['source_type']} | Page: {r.get('page_number','N/A')}]\n{r['content']}"
        )

        sources.append(Source(
            id=r["id"],
            title=r["title"] or r["filename"],
            content_snippet=r["content"][:200] + "...",
            source_type=r["source_type"],
            url=r.get("source_url"),
            page=r.get("page_number"),
            relevance_score=round(min(r.get("reranker_score", r["score"]) / 4.0, 1.0), 2),
            last_modified=r.get("last_modified"),
        ))

    return {
        "intent": intent,
        "context": "\n\n---\n\n".join(context_parts),
        "sources": sources,
        "has_conflict": len(set(s.source_type for s in sources)) > 1,
    }
