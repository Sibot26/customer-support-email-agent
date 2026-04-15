"""Routes for inbox management and viewing emails."""

from fastapi import APIRouter, Depends, HTTPException

from src.core.auth import require_auth
from src.db.repository import EmailRepository

router = APIRouter(prefix="/inbox", tags=["inbox"])


@router.get("")
async def get_inbox(_: str = Depends(require_auth)):
    emails = await EmailRepository.get_inbox()
    return {"emails": emails, "total": len(emails)}


@router.get("/mock-emails/list")
async def get_mock_emails(_: str = Depends(require_auth)) -> list[dict]:
    return [
        {"id": "billing-duplicate", "label": "Billing: Duplicate Charge",
         "sender": "john.doe@example.com", "subject": "I was charged twice this month",
         "body": "Hello, I noticed two identical charges on my account this month for $99.99 each dated March 15th. This appears to be a duplicate charge. Please investigate and issue a refund for the duplicate charge. Thank you."},
        {"id": "refund-request", "label": "Refund: Product Return",
         "sender": "sarah.smith@example.com", "subject": "Requesting refund for product",
         "body": "Hi, I purchased your Premium Suite 3 weeks ago but it doesn't meet my needs. The product is in original, unused condition. I'd like to request a refund. My order number is ORD-2026-45892."},
        {"id": "technical-issue", "label": "Technical: Performance Problem",
         "sender": "mike.jones@example.com", "subject": "Application running very slowly",
         "body": "The dashboard is taking 30+ seconds to load. I've tried clearing cache and restarting my browser but the issue persists. I'm using Chrome on Windows 11. This is impacting my workflow significantly."},
        {"id": "complaint-poor-service", "label": "Complaint: Service Quality",
         "sender": "emma.wilson@example.com", "subject": "Very disappointed with your service",
         "body": "I've been a customer for 2 years but I'm extremely frustrated. Your support team took 5 days to respond to my last ticket, and the response was unhelpful. The recent outage lasted 8 hours with no communication. This is unacceptable for a paid service."},
        {"id": "general-inquiry", "label": "General: Account Question",
         "sender": "alex.brown@example.com", "subject": "How do I upgrade my plan",
         "body": "I'm currently on the Free plan and want to upgrade to Pro. I have a few questions: 1) Will my data transfer over? 2) Is there a discount for annual billing? 3) Can I cancel anytime? Thanks!"},
    ]


@router.get("/{message_id}")
async def get_email_detail(message_id: str, _: str = Depends(require_auth)):
    email = await EmailRepository.get_email_detail(message_id)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return email


@router.delete("/{message_id}")
async def delete_email(message_id: str, _: str = Depends(require_auth)):
    await EmailRepository.delete_email(message_id)
    return {"status": "deleted", "message_id": message_id}
