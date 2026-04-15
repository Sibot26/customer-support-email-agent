"""Node: generate a draft response for the email."""

from langchain_core.messages import HumanMessage

from src.core.llm import get_llm
from src.prompts.templates import CONTEXT_SECTION_TEMPLATE, RESPONDER_PROMPT
from src.schemas.state import AgentState


def generate_response(state: AgentState) -> AgentState:
    """Generate a draft reply using the classified category and retrieved context."""
    email = state["email"]
    llm = get_llm()

    context_section = ""
    if state.get("context"):
        context_section = CONTEXT_SECTION_TEMPLATE.format(context=state["context"])

    prompt = RESPONDER_PROMPT.format(
        category=state.get("category", "unknown"),
        priority=state.get("priority", "medium"),
        subject=email.subject,
        body=email.body,
        context_section=context_section,
    )

    response = llm.invoke([HumanMessage(content=prompt)])
    state["draft_response"] = response.content.strip()

    return state
