"""
Reasoning Agent — Azure AI Foundry Multi-Step Reasoning
Implements explicit reasoning chain for complex queries.
"""
from typing import Dict, List
from app.connectors.azure_openai_client import chat_completion
from app.agents.retrieval_agent import retrieve_knowledge

REASONING_SYSTEM = """You are a reasoning assistant that breaks down complex queries into steps.
Output ONLY valid JSON:
{
  "reasoning_steps": ["step 1", "step 2", "step 3"],
  "sub_queries": ["query 1", "query 2"],
  "final_synthesis": "how to combine results"
}"""

def reason_and_retrieve(query: str) -> Dict:
    """Multi-step reasoning with retrieval."""
    # Step 1: Generate reasoning chain
    reasoning_prompt = f"Break down this query into logical steps: {query}"
    reasoning_raw = chat_completion(
        system_prompt=REASONING_SYSTEM,
        messages=[{"role": "user", "content": reasoning_prompt}],
        temperature=0.1,
        max_tokens=500,
    )
    
    try:
        import json
        reasoning = json.loads(reasoning_raw.strip().replace("```json", "").replace("```", ""))
    except:
        reasoning = {"reasoning_steps": [query], "sub_queries": [query], "final_synthesis": "direct answer"}
    
    # Step 2: Execute sub-queries
    all_sources = []
    all_context = []
    for sub_q in reasoning.get("sub_queries", [query])[:3]:
        result = retrieve_knowledge(sub_q, top_k=3)
        all_sources.extend(result["sources"])
        all_context.append(result["context"])
    
    # Step 3: Synthesize
    synthesis_prompt = f"""Reasoning steps: {reasoning['reasoning_steps']}
Context from retrieval:
{chr(10).join(all_context)}

Original query: {query}
Synthesis strategy: {reasoning['final_synthesis']}

Provide comprehensive answer."""
    
    answer = chat_completion(
        system_prompt="You are an expert synthesizer. Combine information logically.",
        messages=[{"role": "user", "content": synthesis_prompt}],
        temperature=0.2,
        max_tokens=2000,
    )
    
    return {
        "answer": answer,
        "reasoning_steps": reasoning.get("reasoning_steps", []),
        "sources": all_sources,
        "synthesis_method": reasoning.get("final_synthesis", "")
    }
