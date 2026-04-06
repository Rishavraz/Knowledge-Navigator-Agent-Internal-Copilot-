"""
Configuration manager for HCLTech Knowledge Navigator Agent.
Loads settings from environment variables with sensible defaults.
"""
import os
from functools import lru_cache
from typing import Optional
from dotenv import load_dotenv

# Load .env file
load_dotenv()


class Settings:
    """Application settings."""
    
    # ── Azure OpenAI Configuration ─────────────────────────────────────────
    azure_openai_api_key: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    azure_openai_endpoint: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    azure_openai_api_version: str = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01")
    azure_openai_deployment_name: str = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "gpt-4o")
    azure_openai_embedding_deployment: str = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large")
    
    # ── Azure AI Search Configuration ──────────────────────────────────────
    azure_search_endpoint: str = os.getenv("AZURE_SEARCH_ENDPOINT", "")
    azure_search_api_key: str = os.getenv("AZURE_SEARCH_API_KEY", "")
    azure_search_index_name: str = os.getenv("AZURE_SEARCH_INDEX_NAME", "knowledge-navigator-index")
    
    # ── SharePoint / Microsoft Graph Configuration ─────────────────────────
    sharepoint_tenant_id: str = os.getenv("SHAREPOINT_TENANT_ID", "")
    sharepoint_client_id: str = os.getenv("SHAREPOINT_CLIENT_ID", "")
    sharepoint_client_secret: str = os.getenv("SHAREPOINT_CLIENT_SECRET", "")
    sharepoint_site_id: str = os.getenv("SHAREPOINT_SITE_ID", "")
    
    # ── Application Configuration ──────────────────────────────────────────
    app_name: str = "HCLTech Knowledge Navigator"
    app_version: str = "2.0.0"
    debug: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # ── Search Configuration ───────────────────────────────────────────────
    top_k_results: int = int(os.getenv("TOP_K_RESULTS", "5"))
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "1024"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "128"))
    
    # ── CORS Configuration ─────────────────────────────────────────────────
    cors_origins: str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
    
    # ── Model Configuration ────────────────────────────────────────────────
    temperature: float = float(os.getenv("TEMPERATURE", "0.2"))
    max_tokens: int = int(os.getenv("MAX_TOKENS", "2000"))
    
    # ── Conversation Memory ────────────────────────────────────────────────
    max_conversation_history: int = int(os.getenv("MAX_CONVERSATION_HISTORY", "10"))
    
    # ── Feature Flags ──────────────────────────────────────────────────────
    enable_semantic_reranking: bool = os.getenv("ENABLE_SEMANTIC_RERANKING", "True").lower() == "true"
    enable_conflict_detection: bool = os.getenv("ENABLE_CONFLICT_DETECTION", "True").lower() == "true"
    enable_recommendations: bool = os.getenv("ENABLE_RECOMMENDATIONS", "True").lower() == "true"
    
    def __init__(self):
        """Validate critical settings on initialization."""
        if not self.azure_openai_api_key:
            raise ValueError("❌ AZURE_OPENAI_API_KEY not set in environment")
        if not self.azure_openai_endpoint:
            raise ValueError("❌ AZURE_OPENAI_ENDPOINT not set in environment")
        if not self.azure_search_endpoint:
            raise ValueError("❌ AZURE_SEARCH_ENDPOINT not set in environment")
        if not self.azure_search_api_key:
            raise ValueError("❌ AZURE_SEARCH_API_KEY not set in environment")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Get cached settings singleton."""
    return Settings()


if __name__ == "__main__":
    # Test configuration
    settings = get_settings()
    print("✅ Configuration loaded successfully!")
    print(f"   App: {settings.app_name} v{settings.app_version}")
    print(f"   Azure OpenAI: {settings.azure_openai_endpoint}")
    print(f"   Azure Search: {settings.azure_search_endpoint}")
    print(f"   Search Index: {settings.azure_search_index_name}")
