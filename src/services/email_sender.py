"""Email sending service — SMTP with optional SendGrid fallback."""

import logging
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from src.core.config import settings

logger = logging.getLogger(__name__)


async def send_email(
    recipient: str,
    subject: str,
    body: str,
    sender: Optional[str] = None,
) -> bool:
    """Send a reply email to the customer via SMTP.

    Falls back to logging the email if SMTP is not configured.
    """
    from_addr = sender or settings.smtp_from_email

    # If SMTP is not configured, log and return True (dev/test mode)
    if not settings.smtp_host:
        logger.info(
            "[EMAIL - NO SMTP] To: %s | Subject: Re: %s\n%s",
            recipient,
            subject,
            body,
        )
        return True

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"Re: {subject}"
        msg["From"] = from_addr
        msg["To"] = recipient
        msg.attach(MIMEText(body, "plain"))

        context = ssl.create_default_context()

        if settings.smtp_use_tls:
            with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port, context=context) as server:
                if settings.smtp_username and settings.smtp_password:
                    server.login(settings.smtp_username, settings.smtp_password)
                server.sendmail(from_addr, recipient, msg.as_string())
        else:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as server:
                server.ehlo()
                server.starttls(context=context)
                if settings.smtp_username and settings.smtp_password:
                    server.login(settings.smtp_username, settings.smtp_password)
                server.sendmail(from_addr, recipient, msg.as_string())

        logger.info("Email sent to %s | Subject: Re: %s", recipient, subject)
        return True

    except Exception as exc:
        logger.error("Failed to send email to %s: %s", recipient, exc)
        return False
