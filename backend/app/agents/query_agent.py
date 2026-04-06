"""
Query Agent — Intent classification and query understanding.
Routes user queries to appropriate handlers based on intent detection.
"""
import json
from typing import Optional
from app.models.schemas import IntentType


INTENT_CLASSIFIER_PROMPT = """You are an expert query classifier for HCLTech's internal knowledge system.
Analyze the user query and classify it into ONE of these intents:

1. POLICY_SEARCH: Questions about HR policies, benefits, leave, compensation, ethics, compliance
   Examples: "remote work policy", "annual leave days", "expense policy"

2. TECHNICAL_DOCS: Questions about technical processes, architecture, tools, codebases, CI/CD
   Examples: "code review process", "deployment steps", "tech stack"

3. SUMMARY_REQUEST: Requests to summarize meetings, documents, or threads
   Examples: "summarize this meeting", "give me a brief of this email"

4. TASK_AUTOMATION: Requests to generate artifacts or automate tasks
   Examples: "generate onboarding checklist", "create action items"

5. ONBOARDING_REQUEST: Specific onboarding and new employee setup questions
   Examples: "onboarding checklist for engineer", "first day setup"

6. RECOMMENDATION_REQUEST: Requests for document/resource recommendations
   Examples: "what docs should I read", "recommend resources for"

7. GENERAL_KNOWLEDGE: General company knowledge, culture, people, history
   Examples: "company history", "organizational structure", "team info"

Return ONLY valid JSON in this format:
{
  "intent": "INTENT_NAME",
  "confidence": 0.95,
  "reasoning": "Brief explanation"
}"""


def classify_intent(query: str, context: Optional[dict] = None) -> IntentType:
    """
    Classify user query intent for routing.
    Falls back to GENERAL_KNOWLEDGE if unsure.
    """
    # Import here to avoid circular imports
    from app.connectors.azure_openai_client import chat_completion
    
    try:
        response_text = chat_completion(
            system_prompt=INTENT_CLASSIFIER_PROMPT,
            messages=[{"role": "user", "content": query}],
            temperature=0.1,
            max_tokens=200,
        )
        
        # Parse JSON response
        clean_response = response_text.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(clean_response)
        
        # Validate and return
        intent_str = result.get("intent", "GENERAL_KNOWLEDGE").upper()
        try:
            return IntentType(intent_str)
        except ValueError:
            return IntentType.GENERAL_KNOWLEDGE
            
    except Exception as e:
        print(f"⚠️  Intent classification error: {e}. Defaulting to GENERAL_KNOWLEDGE")
        return IntentType.GENERAL_KNOWLEDGE


def should_retrieve_context(intent: IntentType) -> bool:
    """Determine if query requires knowledge base retrieval."""
    no_retrieval_intents = {
        IntentType.TASK_AUTOMATION,
        IntentType.ONBOARDING_REQUEST,
    }
    return intent not in no_retrieval_intents


def route_to_agent(intent: IntentType) -> str:
    """Determine which agent should handle this intent."""
    routing = {
        IntentType.POLICY_SEARCH: "retrieval_agent",
        IntentType.TECHNICAL_DOCS: "retrieval_agent",
        IntentType.GENERAL_KNOWLEDGE: "retrieval_agent",
        IntentType.SUMMARY_REQUEST: "task_agent",
        IntentType.TASK_AUTOMATION: "task_agent",
        IntentType.ONBOARDING_REQUEST: "task_agent",
        IntentType.RECOMMENDATION_REQUEST: "retrieval_agent",
    }
    return routing.get(intent, "retrieval_agent")


def get_intent_metadata(intent: IntentType) -> dict:
    """Get UI metadata for intent (icon, color, label)."""
    metadata_map = {
        IntentType.POLICY_SEARCH: {
            "icon": "📋",
            "color": "#6366f1",
            "label": "Policy Search",
            "description": "Company policies and benefits"
        },
        IntentType.TECHNICAL_DOCS: {
            "icon": "⚙️",
            "color": "#10b981",
            "label": "Technical Docs",
            "description": "Technical processes and architecture"
        },
        IntentType.SUMMARY_REQUEST: {
            "icon": "📝",
            "color": "#f59e0b",
            "label": "Summarize",
            "description": "Meeting and document summaries"
        },
        IntentType.TASK_AUTOMATION: {
            "icon": "🤖",
            "color": "#ec4899",
            "label": "Automation",
            "description": "Generate checklists and artifacts"
        },
        IntentType.ONBOARDING_REQUEST: {
            "icon": "🎯",
            "color": "#06b6d4",
            "label": "Onboarding",
            "description": "New employee setup"
        },
        IntentType.RECOMMENDATION_REQUEST: {
            "icon": "💡",
            "color": "#8b5cf6",
            "label": "Recommendations",
            "description": "Resource recommendations"
        },
        IntentType.GENERAL_KNOWLEDGE: {
            "icon": "💡",
            "color": "#14b8a6",
            "label": "Knowledge",
            "description": "Company knowledge and culture"
        },
    }
    return metadata_map.get(intent, {"icon": "❓", "color": "#64748b", "label": "Query"})


if __name__ == "__main__":
    # Test intent classification
    test_queries = [
        "What is the remote work policy?",
        "How do I deploy code?",
        "Summarize yesterday's standup",
        "Generate onboarding for a new engineer",
        "What's the company history?",
    ]
    
    for query in test_queries:
        intent = classify_intent(query)
        metadata = get_intent_metadata(intent)
        print(f"Query: {query}")
        print(f"  Intent: {intent.value}")
        print(f"  Metadata: {metadata}")
        print()
