"""Human review endpoints — approve or reject flagged emails."""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from src.core.auth import require_auth
from src.db.repository import EmailRepository
from src.services.email_sender import send_email

router = APIRouter(prefix="/review", tags=["human-review"])


class ReviewDecision(BaseModel):
    decision: str
    reviewer_note: str = ""
    edited_response: str = ""


@router.get("/pending")
async def list_pending_reviews(_: str = Depends(require_auth)):
    emails = await EmailRepository.list_pending_reviews()
    return {"emails": emails, "total": len(emails)}


@router.post("/{message_id}")
async def submit_review(message_id: str, payload: ReviewDecision, _: str = Depends(require_auth)):
    email = await EmailRepository.get_email_detail(message_id)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    if email.get("category") is None:
        raise HTTPException(status_code=400, detail="Email has no agent output yet")

    decision = payload.decision.lower()
    if decision not in ("approve", "reject"):
        raise HTTPException(status_code=422, detail="decision must be 'approve' or 'reject'")

    if decision == "approve":
        body = payload.edited_response.strip() or email.get("draft_response", "")
        await send_email(recipient=email["sender"], subject=email["subject"], body=body)

    await EmailRepository.save_human_review(
        message_id=message_id, decision=decision,
        reviewer_note=payload.reviewer_note or None,
    )
    return {"message_id": message_id, "decision": decision, "sent": decision == "approve"}


@router.get("/{message_id}")
async def get_review(message_id: str, _: str = Depends(require_auth)):
    review = await EmailRepository.get_human_review(message_id)
    if not review:
        raise HTTPException(status_code=404, detail="No review found for this email")
    return review
