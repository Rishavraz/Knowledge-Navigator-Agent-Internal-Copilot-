# backend/main_copilot.py
"""
Main Copilot Orchestrator — Azure AI Foundry-style multi-step reasoning:
  1. Classify intent (Query Agent)
  2. Retrieve from Azure AI Search (Retrieval Agent)
  3. Generate grounded answer (Azure OpenAI GPT-4o)
  4. Suggest contextual actions (Task Agent)
  5. Return structured response
"""
from .agents.retrieval_agent import retrieve_knowledge
from .agents.task_agent import multi_document_answer, suggest_actions, get_recommendations
from .models.schemas import ChatResponse, IntentType
from .knowledge.azure_openai_client import chat_completion

COPILOT_SYSTEM = """You are the HCLTech Knowledge Navigator — an enterprise AI assistant trusted by employees
to find accurate, up-to-date information from internal company knowledge.

Your responsibilities:
- Answer questions using ONLY the provided internal document context
- Always cite which document/source your answer comes from
- If the context doesn't contain the answer, say so clearly and suggest contacting HR or IT
- Be concise, professional, and actionable
- For policies, always mention the effective date if available
- Format your response with clear structure (use **bold** for key points)

End every response with:
📎 Sources used: [list filenames]"""

CONVERSATION_SYSTEM = """You are HCLTech's Knowledge Navigator with memory of the conversation.
Use the conversation history for context.
Answer from the provided knowledge context.
Be concise and professional."""


def get_answer(
    user_query: str,
    conversation_history: list = None,
    enable_actions: bool = False,
) -> ChatResponse:
    """
    Full RAG pipeline with multi-agent orchestration.
    """
    # Step 1: Retrieve relevant knowledge from Azure AI Search
    knowledge = retrieve_knowledge(user_query)
    intent = knowledge["intent"]
    context = knowledge["context"]
    sources = knowledge["sources"]

    # Step 2: Build conversation messages
    messages = []
    if conversation_history:
        for msg in conversation_history[-6:]:  # Last 3 turns
            messages.append({"role": msg.role, "content": msg.content})

    # Step 3: Generate grounded answer
    if knowledge["has_conflict"] or len(sources) > 2:
        # Multi-document synthesis path
        answer = multi_document_answer(user_query, context, knowledge["has_conflict"])
    else:
        # Standard RAG path
        user_prompt = f"""Context from internal documents:
{context}

Employee question: {user_query}

Please answer based on the context above."""
        messages.append({"role": "user", "content": user_prompt})

        answer = chat_completion(
            system_prompt=COPILOT_SYSTEM,
            messages=messages,
            temperature=0.3,
            max_tokens=1500,
        )

    # Step 4: Contextual actions (optional)
    actions = []
    if enable_actions:
        actions = suggest_actions(user_query, answer)

    # Step 5: Related document recommendations
    current_filenames = [s.title for s in sources]
    related_docs = get_recommendations(user_query, current_filenames)

    # Map intent string to enum
    intent_map = {
        "POLICY_SEARCH": IntentType.POLICY_SEARCH,
        "TECHNICAL_DOCS": IntentType.TECHNICAL_DOCS,
        "SUMMARY_REQUEST": IntentType.SUMMARY_REQUEST,
        "TASK_AUTOMATION": IntentType.TASK_AUTOMATION,
        "SHAREPOINT_QUERY": IntentType.SHAREPOINT_QUERY,
        "EMAIL_SEARCH": IntentType.EMAIL_SEARCH,
    }
    intent_enum = intent_map.get(intent, IntentType.GENERAL_KNOWLEDGE)

    # Confidence based on top source score
    confidence = round(sources[0].relevance_score if sources else 0.0, 2)

    return ChatResponse(
        answer=answer,
        sources=sources,
        intent=intent_enum,
        confidence=confidence,
        suggested_actions=actions,
        related_documents=related_docs,
    )
