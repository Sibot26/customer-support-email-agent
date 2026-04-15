"""Inbound email webhooks — SendGrid and Mailgun."""

import logging

from fastapi import APIRouter, Form, HTTPException, Request

from src.db.repository import EmailRepository
from src.schemas.email import IncomingEmail
from src.services.agent_service import process_email
from src.utils.helpers import generate_message_id

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


async def _ingest(sender: str, subject: str, body: str, message_id: str | None = None) -> dict:
    """Shared ingestion logic for all webhook providers."""
    mid = (message_id or generate_message_id()).strip("<>")
    incoming = IncomingEmail(sender=sender, subject=subject, body=body, message_id=mid)

    await EmailRepository.save_email(message_id=mid, sender=sender, subject=subject, body=body)
    response = await process_email(incoming)
    await EmailRepository.save_agent_output(
        message_id=mid,
        category=response.category,
        priority=response.priority,
        draft_response=response.draft_response,
        requires_human_review=response.requires_human_review,
        reasoning=response.reasoning,
    )

    logger.info("Webhook ingested email from %s | subject: %s | category: %s", sender, subject, response.category)
    return {"message_id": mid, "category": str(response.category), "priority": str(response.priority)}


# ── SendGrid Inbound Parse ─────────────────────────────────────────────────────
# Docs: https://docs.sendgrid.com/for-developers/parsing-email/setting-up-the-inbound-parse-webhook

@router.post("/sendgrid")
async def sendgrid_inbound(
    request: Request,
    sender: str = Form(alias="from", default=""),
    subject: str = Form(default="(No subject)"),
    text: str = Form(default=""),
    html: str = Form(default=""),
    headers: str = Form(default=""),
):
    """Receive inbound emails via SendGrid Inbound Parse."""
    body = text.strip() or _strip_html(html)
    if not body:
        raise HTTPException(status_code=422, detail="Empty email body")

    message_id = _extract_header(headers, "Message-ID")
    from_addr = _parse_from(sender)

    return await _ingest(sender=from_addr, subject=subject, body=body, message_id=message_id)


# ── Mailgun Inbound ────────────────────────────────────────────────────────────
# Docs: https://documentation.mailgun.com/docs/mailgun/user-manual/receive-forward-store/

@router.post("/mailgun")
async def mailgun_inbound(
    sender: str = Form(alias="sender", default=""),
    subject: str = Form(default="(No subject)"),
    body_plain: str = Form(alias="body-plain", default=""),
    body_html: str = Form(alias="body-html", default=""),
    message_id: str = Form(alias="Message-Id", default=""),
):
    """Receive inbound emails via Mailgun Routes."""
    body = body_plain.strip() or _strip_html(body_html)
    if not body:
        raise HTTPException(status_code=422, detail="Empty email body")

    return await _ingest(sender=sender, subject=subject, body=body, message_id=message_id or None)


# ── Generic webhook (for testing / other providers) ───────────────────────────

@router.post("/generic")
async def generic_inbound(request: Request):
    """Generic JSON webhook: {sender, subject, body, message_id?}"""
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=422, detail="Invalid JSON body")

    sender = data.get("sender", "").strip()
    subject = data.get("subject", "(No subject)").strip()
    body = data.get("body", "").strip()

    if not sender or not body:
        raise HTTPException(status_code=422, detail="sender and body are required")

    return await _ingest(
        sender=sender, subject=subject, body=body,
        message_id=data.get("message_id"),
    )


# ── Helpers ───────────────────────────────────────────────────────────────────

def _parse_from(value: str) -> str:
    """Extract email address from 'Name <addr>' format."""
    if "<" in value and ">" in value:
        return value.split("<")[1].rstrip(">").strip()
    return value.strip()


def _extract_header(raw_headers: str, name: str) -> str | None:
    for line in raw_headers.splitlines():
        if line.lower().startswith(name.lower() + ":"):
            return line.split(":", 1)[1].strip()
    return None


def _strip_html(html: str) -> str:
    """Very basic HTML → plain text."""
    import re
    text = re.sub(r"<[^>]+>", " ", html)
    return " ".join(text.split())
