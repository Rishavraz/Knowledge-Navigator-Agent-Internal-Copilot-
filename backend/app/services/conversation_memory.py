"""
Conversation Memory — Session management and conversation history tracking.
Maintains user context across multiple turns while respecting memory limits.
"""
import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional
from app.models.schemas import ConversationSession, ConversationMessage, IntentType


class ConversationMemory:
    """In-memory session manager for conversation history."""
    
    def __init__(self, max_sessions: int = 100, max_history_per_session: int = 50):
        """Initialize conversation memory."""
        self.sessions: Dict[str, ConversationSession] = {}
        self.max_sessions = max_sessions
        self.max_history = max_history_per_session
    
    def create_session(self, user_id: Optional[str] = None) -> str:
        """Create a new conversation session."""
        session_id = str(uuid.uuid4())
        session = ConversationSession(session_id=session_id, user_id=user_id)
        self.sessions[session_id] = session
        
        # Cleanup old sessions if limit exceeded
        if len(self.sessions) > self.max_sessions:
            oldest_session_id = min(
                self.sessions.keys(),
                key=lambda k: self.sessions[k].created_at
            )
            del self.sessions[oldest_session_id]
        
        return session_id
    
    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        intent: Optional[IntentType] = None,
        sources: Optional[List] = None,
    ) -> bool:
        """Add message to session history."""
        if session_id not in self.sessions:
            return False
        
        session = self.sessions[session_id]
        message = ConversationMessage(
            role=role,
            content=content,
            intent=intent,
            sources=sources or []
        )
        
        session.messages.append(message)
        session.last_updated = datetime.utcnow()
        
        # Trim history if exceeds limit
        if len(session.messages) > self.max_history:
            # Keep system context (first message) and recent messages
            session.messages = session.messages[:1] + session.messages[-self.max_history+1:]
        
        return True
    
    def get_session(self, session_id: str) -> Optional[ConversationSession]:
        """Retrieve a session."""
        return self.sessions.get(session_id)
    
    def get_formatted_history(self, session_id: str, max_turns: int = 5) -> List[Dict]:
        """Get formatted conversation history for context."""
        if session_id not in self.sessions:
            return []
        
        session = self.sessions[session_id]
        messages = session.messages[-max_turns * 2:]  # Get last N turns
        
        return [
            {
                "role": msg.role,
                "content": msg.content
            }
            for msg in messages
        ]
    
    def get_session_summary(self, session_id: str) -> Dict:
        """Get session metadata and summary."""
        if session_id not in self.sessions:
            return {}
        
        session = self.sessions[session_id]
        intent_counts = {}
        
        for msg in session.messages:
            if msg.intent:
                intent_counts[msg.intent.value] = intent_counts.get(msg.intent.value, 0) + 1
        
        return {
            "session_id": session_id,
            "user_id": session.user_id,
            "created_at": session.created_at.isoformat(),
            "last_updated": session.last_updated.isoformat(),
            "total_messages": len(session.messages),
            "dominant_intent": max(intent_counts.items(), key=lambda x: x[1])[0] if intent_counts else None,
            "intents_detected": intent_counts,
        }
    
    def clear_session(self, session_id: str) -> bool:
        """Clear a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
    
    def export_session(self, session_id: str, format: str = "json") -> Optional[str]:
        """Export session history in specified format."""
        if session_id not in self.sessions:
            return None
        
        session = self.sessions[session_id]
        
        if format == "json":
            data = {
                "session_id": session.session_id,
                "user_id": session.user_id,
                "created_at": session.created_at.isoformat(),
                "messages": [
                    {
                        "role": msg.role,
                        "content": msg.content,
                        "timestamp": msg.timestamp.isoformat(),
                        "intent": msg.intent.value if msg.intent else None,
                    }
                    for msg in session.messages
                ]
            }
            return json.dumps(data, indent=2)
        
        elif format == "markdown":
            lines = [
                f"# Conversation Session: {session_id}",
                f"**User:** {session.user_id or 'Anonymous'}",
                f"**Created:** {session.created_at.isoformat()}",
                "",
            ]
            
            for msg in session.messages:
                role_display = "**👤 User**" if msg.role == "user" else "**🤖 Assistant**"
                lines.append(f"\n{role_display}")
                if msg.intent:
                    lines.append(f"_Intent: {msg.intent.value}_")
                lines.append(f"\n{msg.content}")
            
            return "\n".join(lines)
        
        return None


# Global in-memory session manager
_session_manager = None


def get_session_manager() -> ConversationMemory:
    """Get or create global session manager."""
    global _session_manager
    if _session_manager is None:
        _session_manager = ConversationMemory()
    return _session_manager


def build_conversation_context(
    session_id: Optional[str],
    new_query: str,
    max_context_turns: int = 3
) -> tuple[List[Dict], Optional[str]]:
    """
    Build conversation context for multi-turn RAG.
    Returns (formatted_history, session_summary)
    """
    manager = get_session_manager()
    
    if not session_id:
        return [], None
    
    session = manager.get_session(session_id)
    if not session:
        return [], None
    
    history = manager.get_formatted_history(session_id, max_context_turns)
    summary = manager.get_session_summary(session_id)
    
    return history, json.dumps(summary) if summary else None


if __name__ == "__main__":
    # Test conversation memory
    manager = get_session_manager()
    
    # Create session
    session_id = manager.create_session(user_id="user123")
    print(f"Created session: {session_id}")
    
    # Add messages
    manager.add_message(session_id, "user", "What is the remote work policy?", IntentType.POLICY_SEARCH)
    manager.add_message(session_id, "assistant", "The remote work policy allows...", IntentType.POLICY_SEARCH)
    manager.add_message(session_id, "user", "How many days off do I get?", IntentType.POLICY_SEARCH)
    
    # Get summary
    summary = manager.get_session_summary(session_id)
    print(f"\nSession Summary:\n{json.dumps(summary, indent=2)}")
    
    # Export
    exported = manager.export_session(session_id, format="markdown")
    print(f"\nExported Session:\n{exported}")
