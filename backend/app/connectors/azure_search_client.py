# backend/app/connectors/azure_search_client.py
"""
Azure AI Search — handles:
  - Index creation with vector fields
  - Document ingestion (text chunks + embeddings)
  - Hybrid search (keyword + vector + semantic reranking)
"""
import os
import uuid
from typing import List, Optional
from azure.search.documents import SearchClient
from azure.search.documents.aio import SearchClient as AsyncSearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    SimpleField,
    SearchableField,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
    SemanticConfiguration,
    SemanticSearch,
    SemanticPrioritizedFields,
    SemanticField,
)
from azure.search.documents.models import VectorizedQuery
from azure.core.credentials import AzureKeyCredential

from app.config import get_settings


def get_search_client() -> SearchClient:
    settings = get_settings()
    return SearchClient(
        endpoint=settings.azure_search_endpoint,
        index_name=settings.azure_search_index_name,
        credential=AzureKeyCredential(settings.azure_search_api_key),
    )


def get_index_client() -> SearchIndexClient:
    settings = get_settings()
    return SearchIndexClient(
        endpoint=settings.azure_search_endpoint,
        credential=AzureKeyCredential(settings.azure_search_api_key),
    )


def create_index_if_not_exists():
    """Create the Azure AI Search index with vector + semantic search support."""
    settings = get_settings()
    index_client = get_index_client()

    # Define fields
    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True, filterable=True),
        SearchableField(name="title", type=SearchFieldDataType.String, analyzer_name="en.microsoft"),
        SearchableField(name="content", type=SearchFieldDataType.String, analyzer_name="en.microsoft"),
        SimpleField(name="source_type", type=SearchFieldDataType.String, filterable=True, facetable=True),
        SimpleField(name="source_url", type=SearchFieldDataType.String),
        SimpleField(name="filename", type=SearchFieldDataType.String, filterable=True),
        SimpleField(name="page_number", type=SearchFieldDataType.String),
        SimpleField(name="last_modified", type=SearchFieldDataType.String),
        SearchField(
            name="content_vector",
            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
            searchable=True,
            vector_search_dimensions=3072,  # text-embedding-3-large
            vector_search_profile_name="hnsw-profile",
        ),
    ]

    # Vector search config
    vector_search = VectorSearch(
        algorithms=[HnswAlgorithmConfiguration(name="hnsw-config")],
        profiles=[VectorSearchProfile(name="hnsw-profile", algorithm_configuration_name="hnsw-config")],
    )

    # Semantic search config
    semantic_config = SemanticConfiguration(
        name="semantic-config",
        prioritized_fields=SemanticPrioritizedFields(
            title_field=SemanticField(field_name="title"),
            content_fields=[SemanticField(field_name="content")],
        ),
    )
    semantic_search = SemanticSearch(configurations=[semantic_config])

    index = SearchIndex(
        name=settings.azure_search_index_name,
        fields=fields,
        vector_search=vector_search,
        semantic_search=semantic_search,
    )

    try:
        index_client.create_or_update_index(index)
        print(f"✅ Search index '{settings.azure_search_index_name}' ready.")
    except Exception as e:
        print(f"⚠️  Index creation error: {e}")


def upload_documents(chunks: List[dict]) -> int:
    """Upload document chunks with embeddings to Azure AI Search."""
    client = get_search_client()
    result = client.upload_documents(documents=chunks)
    succeeded = sum(1 for r in result if r.succeeded)
    return succeeded


def hybrid_search(query: str, query_vector: List[float], top_k: int = 5,
                  source_filter: Optional[str] = None) -> List[dict]:
    """
    Run hybrid search: keyword + vector + semantic reranking.
    This is the Azure AI Search best practice for RAG.
    """
    client = get_search_client()

    vector_query = VectorizedQuery(
        vector=query_vector,
        k_nearest_neighbors=top_k,
        fields="content_vector",
    )

    filter_expr = f"source_type eq '{source_filter}'" if source_filter else None

    results = client.search(
        search_text=query,
        vector_queries=[vector_query],
        filter=filter_expr,
        select=["id", "title", "content", "source_type", "source_url",
                "filename", "page_number", "last_modified"],
        query_type="semantic",
        semantic_configuration_name="semantic-config",
        query_caption="extractive",
        query_answer="extractive",
        top=top_k,
    )

    docs = []
    for r in results:
        docs.append({
            "id": r["id"],
            "title": r.get("title", ""),
            "content": r.get("content", ""),
            "source_type": r.get("source_type", "Upload"),
            "source_url": r.get("source_url", ""),
            "filename": r.get("filename", ""),
            "page_number": r.get("page_number", ""),
            "last_modified": r.get("last_modified", ""),
            "score": r["@search.score"],
            "reranker_score": r.get("@search.reranker_score", 0),
            "caption": r.get("@search.captions", [{}])[0].get("text", "") if r.get("@search.captions") else "",
        })

    return docs


def get_document_count() -> int:
    """Return total documents in the index."""
    try:
        client = get_search_client()
        result = client.search(search_text="*", include_total_count=True, top=0)
        return result.get_count() or 0
    except Exception:
        return 0
