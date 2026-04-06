"""
Pydantic schemas for request/response validation and type safety.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class IntentType(str, Enum):
    """Intent classification for query routing."""
    POLICY_SEARCH = "POLICY_SEARCH"
    TECHNICAL_DOCS = "TECHNICAL_DOCS"
    SUMMARY_REQUEST = "SUMMARY_REQUEST"
    TASK_AUTOMATION = "TASK_AUTOMATION"
    ONBOARDING_REQUEST = "ONBOARDING_REQUEST"
    RECOMMENDATION_REQUEST = "RECOMMENDATION_REQUEST"
    GENERAL_KNOWLEDGE = "GENERAL_KNOWLEDGE"


class Source(BaseModel):
    """Retrieved document source."""
    id: str
    title: str
    content_snippet: str
    source_type: str  # SharePoint, Email, Teams, Upload, etc.
    url: Optional[str] = None
    page: Optional[int] = None
    relevance_score: float = Field(..., ge=0.0, le=1.0)
    last_modified: Optional[str] = None


class ChatRequest(BaseModel):
    """User chat message request."""
    query: str = Field(..., min_length=1, max_length=2000)
    conversation_history: Optional[List[Dict[str, str]]] = None
    enable_actions: Optional[bool] = True
    session_id: Optional[str] = None
    user_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Assistant response with sources and actions."""
    answer: str
    intent: IntentType
    sources: List[Source]
    actions: Optional[List[Dict[str, Any]]] = None
    follow_up_queries: Optional[List[str]] = None
    has_conflict: Optional[bool] = False
    tokens_used: Optional[int] = None
    response_time_ms: Optional[float] = None


class SummaryResponse(BaseModel):
    """Summarization output."""
    summary: str
    key_decisions: List[str] = []
    action_items: List[str] = []
    follow_ups: List[str] = []


class SummaryRequest(BaseModel):
    """Document summarization request."""
    content: str = Field(..., min_length=1, max_length=50000)
    summary_type: str = Field(default="document", pattern="^(meeting|document|email|transcript)$")


class OnboardingRequest(BaseModel):
    """Onboarding checklist generation request."""
    role: str = Field(..., min_length=2, max_length=100)
    department: Optional[str] = None
    location: Optional[str] = None
    start_date: Optional[str] = None


class SearchRequest(BaseModel):
    """Advanced search request."""
    query: str = Field(..., min_length=1)
    source_filter: Optional[str] = None  # SharePoint, Email, Teams
    top_k: Optional[int] = Field(5, ge=1, le=20)


class IngestResponse(BaseModel):
    """File ingestion response."""
    status: str
    filename: str
    chunks_created: int
    document_id: str
    indexed_at: datetime
    message: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    search_index: str
    documents_indexed: int
    azure_services: Dict[str, str]
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ConversationMessage(BaseModel):
    """Single message in conversation."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    intent: Optional[IntentType] = None
    sources: Optional[List[Source]] = []


class ConversationSession(BaseModel):
    """Conversation session tracking."""
    session_id: str
    user_id: Optional[str] = None
    messages: List[ConversationMessage] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = {}


class RecommendationResponse(BaseModel):
    """Document recommendations."""
    recommendations: List[Dict[str, Any]]
    reasoning: str
    relevance_score: float


class ActionItem(BaseModel):
    """Suggested action item."""
    action: str
    type: str  # "link", "task", "document", "contact"
    target: Optional[str] = None
    description: Optional[str] = None
    icon: Optional[str] = None
