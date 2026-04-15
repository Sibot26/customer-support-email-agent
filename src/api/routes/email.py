from fastapi import APIRouter

from src.schemas.email import EmailResponse, IncomingEmail
from src.services.agent_service import process_email
from src.db.repository import EmailRepository
from src.utils.helpers import generate_message_id

router = APIRouter(prefix="/email", tags=["email"])


@router.post("/process", response_model=EmailResponse)
async def process_email_endpoint(payload: IncomingEmail) -> EmailResponse:
    """Submit an incoming email to the support agent for classification and response drafting."""
    # Generate message ID if not provided
    message_id = payload.message_id or generate_message_id()

    # Save incoming email to database
    await EmailRepository.save_email(
        message_id=message_id,
        sender=payload.sender,
        subject=payload.subject,
        body=payload.body,
    )

    # Process email through agent
    response = await process_email(payload)

    # Save agent output to database
    await EmailRepository.save_agent_output(
        message_id=message_id,
        category=response.category,
        priority=response.priority,
        draft_response=response.draft_response,
        requires_human_review=response.requires_human_review,
        reasoning=response.reasoning,
    )

    # Set message_id in response
    response.message_id = message_id
    return response
