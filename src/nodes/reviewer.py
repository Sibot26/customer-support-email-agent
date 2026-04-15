"""Node: decide whether the draft needs human review."""

from src.schemas.email import EmailCategory, EmailPriority
from src.schemas.state import AgentState

# Categories and priorities that always require a human to review
_REVIEW_CATEGORIES = {EmailCategory.COMPLAINT}
_REVIEW_PRIORITIES = {EmailPriority.URGENT}


def review_gate(state: AgentState) -> AgentState:
    """Flag the response for human review when priority is urgent or category is complaint."""
    needs_review = (
        state.get("category") in _REVIEW_CATEGORIES
        or state.get("priority") in _REVIEW_PRIORITIES
    )
    state["requires_human_review"] = needs_review
    return state
