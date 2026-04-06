# backend/app/connectors/azure_openai_client.py
"""
Azure OpenAI wrapper for:
  - Chat completions (GPT-4o)
  - Embeddings (text-embedding-3-large)
"""
from openai import AzureOpenAI
from typing import List
from app.config import get_settings

_client = None


def get_client() -> AzureOpenAI:
    global _client
    if _client is None:
        settings = get_settings()  # Load settings lazily
        _client = AzureOpenAI(
            azure_endpoint=settings.azure_openai_endpoint,
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
        )
    return _client


def generate_embedding(text: str) -> List[float]:
    """Generate embedding vector for a text string."""
    settings = get_settings()
    client = get_client()
    response = client.embeddings.create(
        input=text,
        model=settings.azure_openai_embedding_deployment,
    )
    return response.data[0].embedding


def generate_embeddings_batch(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for a batch of texts (max 16 at a time)."""
    settings = get_settings()
    client = get_client()
    all_embeddings = []
    batch_size = 16
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        response = client.embeddings.create(
            input=batch,
            model=settings.azure_openai_embedding_deployment,
        )
        all_embeddings.extend([r.embedding for r in response.data])
    return all_embeddings


def chat_completion(
    system_prompt: str,
    messages: List[dict],
    temperature: float = 0.3,
    max_tokens: int = 1500,
) -> str:
    """Run a chat completion with Azure OpenAI GPT-4o."""
    settings = get_settings()
    client = get_client()
    full_messages = [{"role": "system", "content": system_prompt}] + messages
    response = client.chat.completions.create(
        model=settings.azure_openai_deployment_name,
        messages=full_messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content
