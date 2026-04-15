"""IMAP email ingestion — polls inbox and feeds unseen emails into the agent pipeline."""

import asyncio
import email
import imaplib
import logging
from email.header import decode_header
from email.utils import parseaddr

from src.core.config import settings
from src.utils.helpers import generate_message_id

logger = logging.getLogger(__name__)


def _decode_str(value: str | bytes | None, charset: str = "utf-8") -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        try:
            return value.decode(charset or "utf-8", errors="replace")
        except Exception:
            return value.decode("latin-1", errors="replace")
    return value


def _decode_header_value(raw: str) -> str:
    parts = decode_header(raw or "")
    result = []
    for fragment, charset in parts:
        result.append(_decode_str(fragment, charset or "utf-8"))
    return "".join(result)


def _extract_body(msg: email.message.Message) -> str:
    """Extract plain-text body from a (potentially multipart) email."""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition", "")):
                payload = part.get_payload(decode=True)
                charset = part.get_content_charset() or "utf-8"
                return _decode_str(payload, charset)
    else:
        payload = msg.get_payload(decode=True)
        charset = msg.get_content_charset() or "utf-8"
        return _decode_str(payload, charset)
    return ""


async def poll_imap_inbox() -> None:
    """Connect to IMAP, fetch UNSEEN emails, run each through the agent, mark SEEN."""
    if not settings.imap_host:
        logger.debug("IMAP not configured — skipping poll")
        return

    # Import here to avoid circular import at module level
    from src.db.repository import EmailRepository
    from src.schemas.email import IncomingEmail
    from src.services.agent_service import process_email

    try:
        if settings.imap_use_ssl:
            mail = imaplib.IMAP4_SSL(settings.imap_host, settings.imap_port)
        else:
            mail = imaplib.IMAP4(settings.imap_host, settings.imap_port)

        mail.login(settings.imap_username, settings.imap_password)
        mail.select(settings.imap_mailbox)

        _, data = mail.search(None, "UNSEEN")
        email_ids = data[0].split()

        if not email_ids:
            logger.debug("IMAP poll: no new emails")
            mail.logout()
            return

        logger.info("IMAP poll: found %d unseen email(s)", len(email_ids))

        for eid in email_ids:
            try:
                _, msg_data = mail.fetch(eid, "(RFC822)")
                raw = msg_data[0][1]
                msg = email.message_from_bytes(raw)

                sender_name, sender_addr = parseaddr(msg.get("From", ""))
                subject = _decode_header_value(msg.get("Subject", "(No subject)"))
                body = _extract_body(msg).strip()

                if not body:
                    logger.warning("IMAP: skipping email with empty body (id=%s)", eid)
                    continue

                message_id = msg.get("Message-ID") or generate_message_id()
                message_id = message_id.strip("<>")

                incoming = IncomingEmail(
                    sender=sender_addr or sender_name,
                    subject=subject,
                    body=body,
                    message_id=message_id,
                )

                await EmailRepository.save_email(
                    message_id=message_id,
                    sender=incoming.sender,
                    subject=incoming.subject,
                    body=incoming.body,
                )

                response = await process_email(incoming)

                await EmailRepository.save_agent_output(
                    message_id=message_id,
                    category=response.category,
                    priority=response.priority,
                    draft_response=response.draft_response,
                    requires_human_review=response.requires_human_review,
                    reasoning=response.reasoning,
                )

                # Mark as SEEN so it's not re-processed
                mail.store(eid, "+FLAGS", "\\Seen")
                logger.info("IMAP: processed email from %s | subject: %s", incoming.sender, subject)

            except Exception as exc:
                logger.error("IMAP: failed to process email id=%s: %s", eid, exc)

        mail.logout()

    except imaplib.IMAP4.error as exc:
        logger.error("IMAP connection error: %s", exc)
    except Exception as exc:
        logger.error("IMAP poll error: %s", exc)
