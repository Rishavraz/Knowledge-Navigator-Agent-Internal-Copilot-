# backend/app/agents/task_agent.py
"""
Task Agent — All automation capabilities:
  - Meeting & document summarization
  - Multi-document summarization (across SharePoint/email)
  - Onboarding checklist generator
  - Smart document recommendations
  - Citation-grounded Q&A
"""
import json
from typing import List
from app.connectors.azure_openai_client import chat_completion
from app.agents.retrieval_agent import retrieve_knowledge
from app.models.schemas import SummaryResponse

# ── Meeting / Document Summarizer ─────────────────────────────────────────

MEETING_SYSTEM = """You are an expert meeting analyst for HCLTech.
Analyze the provided transcript or document and output ONLY valid JSON in this exact schema:
{
  "summary": "2-3 sentence executive summary",
  "key_decisions": ["decision 1", "decision 2"],
  "action_items": ["[Owner] Action item 1", "[Owner] Action item 2"],
  "follow_ups": ["follow-up 1", "follow-up 2"]
}"""


def summarize_content(content: str, summary_type: str = "meeting") -> SummaryResponse:
    """Summarize meeting transcript, document, or email thread."""
    context = f"Content type: {summary_type.upper()}\n\n{content}"
    raw = chat_completion(
        system_prompt=MEETING_SYSTEM,
        messages=[{"role": "user", "content": context}],
        temperature=0.1,
        max_tokens=1000,
    )
    try:
        # Strip markdown fences if present
        clean = raw.strip().replace("```json", "").replace("```", "").strip()
        data = json.loads(clean)
        return SummaryResponse(
            summary=data.get("summary", ""),
            key_decisions=data.get("key_decisions", []),
            action_items=data.get("action_items", []),
            follow_ups=data.get("follow_ups", []),
        )
    except Exception:
        return SummaryResponse(
            summary=raw,
            key_decisions=[],
            action_items=[],
            follow_ups=[],
        )


# ── Multi-Document Summarizer ─────────────────────────────────────────────

MULTI_DOC_SYSTEM = """You are a knowledge synthesis expert at HCLTech.
Given multiple document excerpts from different sources (SharePoint, Teams, email),
synthesize a comprehensive, well-structured answer.
Always cite which document each piece of information comes from.
If sources conflict, note the conflict explicitly.
Format output in clean Markdown."""


def multi_document_answer(query: str, context: str, has_conflict: bool) -> str:
    """Generate a grounded answer from multi-source retrieved context."""
    conflict_note = "\n⚠️ Note: Multiple sources were found. Identify and note any conflicts." if has_conflict else ""
    prompt = f"User question: {query}{conflict_note}\n\nDocument context:\n{context}"
    return chat_completion(
        system_prompt=MULTI_DOC_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=1500,
    )


# ── Onboarding Checklist ──────────────────────────────────────────────────

ONBOARDING_SYSTEM = """You are an HCLTech onboarding specialist.
Generate a comprehensive, realistic onboarding checklist using the provided internal documentation context.
Format as clean Markdown with three phases: Week 1, Week 2, Month 1.
Each phase should have numbered action items with department/contact where relevant.
Keep it practical and specific to HCLTech processes."""


def generate_onboarding_checklist(role: str, department: str = None) -> str:
    """Generate role-specific onboarding checklist from internal docs."""
    search_query = f"onboarding process new employee {role} {department or ''} week 1 setup"
    knowledge = retrieve_knowledge(search_query, top_k=6)

    role_context = f"Role: {role}"
    if department:
        role_context += f"\nDepartment: {department}"

    prompt = f"{role_context}\n\nInternal Documentation:\n{knowledge['context']}"
    return chat_completion(
        system_prompt=ONBOARDING_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=1500,
    )


# ── Smart Recommendations ─────────────────────────────────────────────────

def get_recommendations(query: str, current_sources: List[str] = None) -> List[str]:
    """Return up to 4 related document titles the user might need next."""
    related_queries = [
        query + " related guidelines",
        query + " training documentation",
        query + " approval process",
    ]
    seen = set(current_sources or [])
    recommendations = []

    for q in related_queries:
        results = retrieve_knowledge(q, top_k=2)
        for source in results["sources"]:
            title = source.title
            if title not in seen:
                recommendations.append(title)
                seen.add(title)

    return recommendations[:4]


# ── Contextual Actions ────────────────────────────────────────────────────

ACTION_SYSTEM = """You are an intelligent enterprise assistant at HCLTech.
Based on the user's query and the provided answer, suggest 2-3 specific follow-up actions
the user can take, such as:
- "Open the leave application portal"
- "Send this summary to your manager"
- "Schedule a meeting with HR"
- "Download the policy document"
Return ONLY a JSON array of short action strings. Max 3 items."""


def suggest_actions(query: str, answer: str) -> List[str]:
    """Suggest contextual actions based on query + answer."""
    prompt = f"Query: {query}\nAnswer summary: {answer[:300]}"
    try:
        raw = chat_completion(
            system_prompt=ACTION_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=150,
        )
        clean = raw.strip().replace("```json", "").replace("```", "").strip()
        actions = json.loads(clean)
        return actions[:3] if isinstance(actions, list) else []
    except Exception:
        return []
