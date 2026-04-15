"""Service layer: orchestrates the LangGraph agent for a given email."""

from src.graph.agent import email_agent
from src.schemas.email import EmailResponse, IncomingEmail
from src.schemas.state import AgentState


async def process_email(email: IncomingEmail) -> EmailResponse:
    """Run the email through the agent graph and return a structured response."""
    initial_state: AgentState = {
        "email": email,
        "category": None,
        "priority": None,
        "context": None,
        "draft_response": None,
        "requires_human_review": False,
        "reasoning": None,
        "human_approved_response": None,
        "sent": False,
        "sent_at": None,
        "followup_scheduled": False,
        "followup_task_id": None,
        "messages": [],
    }

    final_state: AgentState = await email_agent.ainvoke(initial_state)

    return EmailResponse(
        message_id=email.message_id,
        category=final_state["category"],
        priority=final_state["priority"],
        draft_response=final_state["draft_response"] or "",
        requires_human_review=final_state["requires_human_review"],
        reasoning=final_state["reasoning"] or "",
    )
