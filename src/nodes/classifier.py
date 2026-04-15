"""Node: classify incoming email by category and priority."""

import json

from langchain_core.messages import HumanMessage

from src.core.llm import get_llm
from src.prompts.templates import CLASSIFY_PROMPT
from src.schemas.email import EmailCategory, EmailPriority
from src.schemas.state import AgentState


def classify_email(state: AgentState) -> AgentState:
    """Classify the email and update state with category, priority, and reasoning."""
    email = state["email"]
    llm = get_llm()

    prompt = CLASSIFY_PROMPT.format(subject=email.subject, body=email.body)

    response = llm.invoke([HumanMessage(content=prompt)])

    # Parse JSON from LLM response
    try:
        raw = response.content.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        data = json.loads(raw.strip())
    except (json.JSONDecodeError, IndexError):
        data = {}

    state["category"] = EmailCategory(data.get("category", EmailCategory.UNKNOWN))
    state["priority"] = EmailPriority(data.get("priority", EmailPriority.MEDIUM))
    state["reasoning"] = data.get("reasoning", "")

    return state
