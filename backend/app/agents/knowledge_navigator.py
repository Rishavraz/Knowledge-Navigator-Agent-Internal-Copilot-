"""
Knowledge Navigator Agent — Enterprise Copilot Orchestrator
Unified multi-agent system for knowledge navigation, RAG, and task automation.

Architecture:
1. Intent Classification (Query Agent)
2. Knowledge Retrieval (Retrieval Agent + Azure AI Search)
3. Multi-turn Context (Conversation Memory)
4. Response Generation (Azure OpenAI GPT-4o)
5. Action Suggestions (Task Agent)
"""
import time
import json
from typing import Optional, List, Dict
from datetime import datetime

from app.models.schemas import (
    ChatResponse, IntentType, ChatRequest, ActionItem
)
from app.agents.query_agent import classify_intent, get_intent_metadata, route_to_agent, should_retrieve_context
from app.services.conversation_memory import get_session_manager, build_conversation_context
from app.agents.retrieval_agent import retrieve_knowledge
from app.connectors.azure_openai_client import chat_completion


# ── System Prompts ─────────────────────────────────────────────────────────

KNOWLEDGE_NAVIGATOR_SYSTEM = """You are HCLTech's Knowledge Navigator — an enterprise AI assistant trusted by 50,000+ employees.

Your Core Purpose:
- Access the unified enterprise knowledge base (SharePoint, Teams, Emails, Wikis)
- Provide accurate, actionable answers with proper source citations
- Route complex questions to the right departments or resources
- Help employees find what they need in seconds, not hours

Your Responsibilities:
1. Answer questions ONLY using provided internal document context
2. Always explicitly cite which source(s) your answer comes from:
   📎 Source: [Document Name] | [Department/Type] | Modified: [Date]
3. If context doesn't cover the question, be honest: "I don't have information about [topic] in our knowledge base. Please contact [relevant team]."
4. For multi-source conflicts, acknowledge them: "⚠️ Note: Different documents have different information about [topic]..."
5. Provide 2-3 follow-up queries that help the user refine their search
6. Keep responses professional, concise, and well-formatted

Response Format:
- Use **bold** for key terms and decisions
- Use bullet points for lists (prefix with "•")
- Use numbered lists for processes (1. 2. 3.)
- Include source citations at the end
- End with suggested follow-up questions

Important:
- NEVER cite sources that weren't provided in the context
- NEVER make up policies or information
- NEVER share confidential or personal information
- If someone asks for sensitive data, decline professionally
- For HR/Legal/Compliance questions, include: "Please verify with [relevant department] for the latest information"

Remember: You're trusted with our organization's knowledge. Accuracy and transparency are everything."""


CONFLICT_RESOLUTION_SYSTEM = """You are a knowledge conflict resolver for HCLTech.

Multiple documents contain conflicting information about the same topic. Your job:
1. Identify each conflicting statement
2. Cite which source says what
3. Check modification dates - newer is typically more accurate
4. Flag policy versions or department-specific variations
5. Recommend the authoritative source when possible
6. Suggest verification with department heads if unclear

Always format conflicts as:
⚠️ **CONFLICT DETECTED:**
- Source A says: [statement] (Last updated: [date])
- Source B says: [statement] (Last updated: [date])
**Recommendation:** [explanation]

Be transparent and helpful."""


CONTEXT_MEMO_SYSTEM = """You are a conversation context summarizer.
Given the conversation history, create a brief 1-2 sentence summary that:
1. Captures the user's main interest area
2. Notes any important context from previous messages
3. Helps the assistant stay on topic

Format as: "User is asking about [TOPIC] in the context of [PREVIOUS_CONTEXT]"
Keep it concise."""


# ── Core Navigation Functions ──────────────────────────────────────────────

def navigate_knowledge(
    query: str,
    session_id: Optional[str] = None,
    user_id: Optional[str] = None,
    enable_actions: bool = True,
) -> ChatResponse:
    """
    Main knowledge navigation pipeline.
    
    Process:
    1. Classify intent
    2. Convert/normalize query
    3. Retrieve knowledge (if needed)
    4. Handle multi-turn context
    5. Generate response
    6. Suggest actions/follow-ups
    """
    start_time = time.time()
    
    # Step 1: Intent Classification
    intent = classify_intent(query)
    intent_meta = get_intent_metadata(intent)
    
    # Step 2: Create/retrieve session
    manager = get_session_manager()
    if not session_id:
        session_id = manager.create_session(user_id)
    else:
        session = manager.get_session(session_id)
        if not session:
            session_id = manager.create_session(user_id)
    
    # Step 3: Build conversation context
    conversation_history, context_memo = build_conversation_context(session_id, query)
    
    # Step 4: Retrieve knowledge if needed
    knowledge = None
    sources = []
    has_conflict = False
    
    if should_retrieve_context(intent):
        knowledge = retrieve_knowledge(query, top_k=5)
        sources = knowledge.get("sources", [])
        has_conflict = knowledge.get("has_conflict", False)
    
    # Step 5: Handle conflicts if detected
    response_text = ""
    if has_conflict and knowledge:
        response_text = _handle_conflicting_knowledge(query, knowledge)
    elif knowledge:
        response_text = _generate_grounded_response(
            query, 
            knowledge.get("context", ""),
            conversation_history,
            context_memo
        )
    else:
        response_text = _generate_contextual_response(query, conversation_history)
    
    # Step 6: Add follow-up suggestions
    follow_ups = _suggest_follow_up_queries(query, intent, response_text)
    
    # Step 7: Suggest actions (if enabled)
    actions = []
    if enable_actions:
        actions = _suggest_actions(intent, query, sources)
    
    # Step 8: Save to conversation memory
    manager.add_message(session_id, "user", query, intent, sources)
    manager.add_message(session_id, "assistant", response_text, intent, sources)
    
    # Calculate metrics
    response_time_ms = (time.time() - start_time) * 1000
    tokens_used = _estimate_tokens(response_text)
    
    # Build response
    response = ChatResponse(
        answer=response_text,
        intent=intent,
        sources=sources,
        actions=actions,
        follow_up_queries=follow_ups,
        has_conflict=has_conflict,
        tokens_used=tokens_used,
        response_time_ms=round(response_time_ms, 2),
    )
    
    return response


# ── Response Generation Functions ──────────────────────────────────────────

def _generate_grounded_response(
    query: str,
    context: str,
    conversation_history: List[Dict],
    context_memo: Optional[str],
) -> str:
    """Generate response grounded in retrieved documents."""
    
    # Build messages
    messages = conversation_history.copy()
    
    if context_memo:
        messages.append({
            "role": "user",
            "content": f"📌 Context from previous questions: {context_memo}\n\n🔍 New question: {query}"
        })
    else:
        messages.append({"role": "user", "content": query})
    
    messages.append({
        "role": "user",
        "content": f"📚 Use these documents to answer:\n\n{context}"
    })
    
    response = chat_completion(
        system_prompt=KNOWLEDGE_NAVIGATOR_SYSTEM,
        messages=messages,
        temperature=0.2,
        max_tokens=2000,
    )
    
    return response.strip()


def _generate_contextual_response(
    query: str,
    conversation_history: List[Dict],
) -> str:
    """Generate response without external knowledge (for task-based queries)."""
    
    messages = conversation_history + [{"role": "user", "content": query}]
    
    response = chat_completion(
        system_prompt=KNOWLEDGE_NAVIGATOR_SYSTEM,
        messages=messages,
        temperature=0.3,
        max_tokens=2000,
    )
    
    return response.strip()


def _handle_conflicting_knowledge(query: str, knowledge: Dict) -> str:
    """Resolve and present conflicting information."""
    
    context = knowledge.get("context", "")
    
    prompt = f"""User Question: {query}

Context with potential conflicts:
{context}

Analyze and resolve any conflicts, citing each source. Format conflicts clearly."""
    
    response = chat_completion(
        system_prompt=CONFLICT_RESOLUTION_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=1500,
    )
    
    return response.strip()


# ── Suggestion Functions ───────────────────────────────────────────────────

def _suggest_follow_up_queries(query: str, intent: IntentType, response: str) -> List[str]:
    """Suggest follow-up queries based on response."""
    
    prompt = f"""Based on the user's question and my response, suggest 2-3 logical follow-up questions that would deepen their understanding.

Original Question: {query}
Intent: {intent.value}

My Response (first 300 chars): {response[:300]}...

Return ONLY a JSON array of follow-up questions (max 15 words each):
["Question 1?", "Question 2?", "Question 3?"]"""
    
    try:
        response_text = chat_completion(
            system_prompt="You are a query suggestion assistant.",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=300,
        )
        
        # Parse and validate
        clean = response_text.strip().replace("```json", "").replace("```", "").strip()
        suggestions = json.loads(clean)
        
        return [str(s)[:100] for s in suggestions[:3]]
    except Exception:
        return []


def _suggest_actions(intent: IntentType, query: str, sources: List) -> List[Dict]:
    """Suggest contextual actions based on intent and response."""
    
    actions = []
    
    # Route-based actions
    if intent == IntentType.POLICY_SEARCH:
        actions.append({
            "type": "contact",
            "action": "Contact HR",
            "target": "hr@hcltech.com",
            "description": "Clarify policy details",
            "icon": "👥"
        })
    
    elif intent == IntentType.TECHNICAL_DOCS:
        actions.append({
            "type": "document",
            "action": "View Technical Wiki",
            "target": "/wiki/technical",
            "description": "Access full technical documentation",
            "icon": "📖"
        })
        actions.append({
            "type": "task",
            "action": "Schedule DevOps Demo",
            "target": "/calendar",
            "description": "Request a walkthrough session",
            "icon": "📅"
        })
    
    elif intent == IntentType.SUMMARY_REQUEST:
        actions.append({
            "type": "task",
            "action": "Export Summary",
            "target": "/export",
            "description": "Save this summary as PDF",
            "icon": "💾"
        })
    
    elif intent == IntentType.ONBOARDING_REQUEST:
        actions.append({
            "type": "document",
            "action": "Download Checklist",
            "target": "/download/checklist",
            "description": "Save as printable PDF",
            "icon": "📋"
        })
    
    # Source-based actions
    for source in sources[:2]:
        if source.url:
            actions.append({
                "type": "link",
                "action": f"Open {source.title}",
                "target": source.url,
                "description": f"View original document ({source.source_type})",
                "icon": "🔗"
            })
    
    return actions[:4]  # Limit to 4 actions


# ── Utility Functions ──────────────────────────────────────────────────────

def _estimate_tokens(text: str) -> int:
    """Rough token estimation (1 token ≈ 4 characters)."""
    return max(int(len(text) / 4), 1)


def get_navigation_stats() -> Dict:
    """Get system-wide navigator statistics."""
    manager = get_session_manager()
    
    total_sessions = len(manager.sessions)
    total_messages = sum(len(s.messages) for s in manager.sessions.values())
    
    intent_distribution = {}
    for session in manager.sessions.values():
        for msg in session.messages:
            if msg.intent:
                intent_distribution[msg.intent.value] = intent_distribution.get(msg.intent.value, 0) + 1
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "active_sessions": total_sessions,
        "total_messages": total_messages,
        "avg_messages_per_session": round(total_messages / total_sessions, 1) if total_sessions > 0 else 0,
        "intent_distribution": intent_distribution,
    }


if __name__ == "__main__":
    # Test navigator
    print("🧭 Knowledge Navigator Agent - Test Mode\n")
    print("This is the orchestration layer. Start the FastAPI server to use the full system.")
    print("\nTest components are available via import.")
