from typing import Annotated, Optional

from langgraph.graph.message import add_messages
from pydantic import BaseModel
from typing_extensions import TypedDict

from src.schemas.email import EmailCategory, EmailPriority, IncomingEmail


class AgentState(TypedDict):
    """LangGraph state passed between nodes."""

    email: IncomingEmail
    category: Optional[EmailCategory]
    priority: Optional[EmailPriority]
    context: Optional[str]                  # retrieved knowledge base context
    draft_response: Optional[str]
    requires_human_review: bool
    reasoning: Optional[str]
    human_approved_response: Optional[str]  # final response after human review
    sent: bool                              # whether email was successfully sent
    sent_at: Optional[str]                  # timestamp of sending
    followup_scheduled: bool                # whether a follow-up was scheduled
    followup_task_id: Optional[str]         # reference to scheduled task
    messages: Annotated[list, add_messages]
