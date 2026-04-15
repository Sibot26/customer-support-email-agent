"""Node: retrieve relevant context from the knowledge base."""

from src.schemas.state import AgentState
from src.services.knowledge_base import get_knowledge_base


def retrieve_context(state: AgentState) -> AgentState:
    """Search FAISS knowledge base for relevant documents and add to state."""
    kb = get_knowledge_base()

    # Build search query from email subject and body
    query = f"{state['email'].subject} {state['email'].body}"

    # Retrieve top-3 relevant document chunks
    relevant_docs = kb.retrieve(query, k=3)

    if relevant_docs:
        # Combine chunks with source info
        context = "\n\n---\n\n".join(relevant_docs)
        state["context"] = context
    else:
        state["context"] = "No relevant documentation found."

    return state
