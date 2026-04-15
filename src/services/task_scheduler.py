"""Follow-up scheduling using APScheduler (AsyncIOScheduler)."""

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore

from src.schemas.email import EmailCategory

logger = logging.getLogger(__name__)

# Days until follow-up per category
FOLLOWUP_DAYS: dict[str, int] = {
    EmailCategory.REFUND: 7,
    EmailCategory.BILLING: 3,
    EmailCategory.TECHNICAL: 2,
    EmailCategory.COMPLAINT: 5,
}

_scheduler: Optional[AsyncIOScheduler] = None


def get_scheduler() -> AsyncIOScheduler:
    """Return the singleton scheduler, creating it if needed."""
    global _scheduler
    if _scheduler is None:
        jobstores = {
            "default": SQLAlchemyJobStore(url="sqlite:///data/scheduler.db"),
        }
        _scheduler = AsyncIOScheduler(jobstores=jobstores, timezone="UTC")
    return _scheduler


def start_scheduler() -> None:
    from src.core.config import settings as _s
    scheduler = get_scheduler()
    if not scheduler.running:
        scheduler.start()
        logger.info("APScheduler started")

    # Register IMAP polling job if configured
    if _s.imap_host and not scheduler.get_job("imap_poll"):
        from src.services.imap_ingestion import poll_imap_inbox
        scheduler.add_job(
            poll_imap_inbox,
            trigger="interval",
            minutes=_s.imap_poll_interval_minutes,
            id="imap_poll",
            replace_existing=True,
        )
        logger.info("IMAP polling scheduled every %d minute(s)", _s.imap_poll_interval_minutes)


def shutdown_scheduler() -> None:
    scheduler = get_scheduler()
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("APScheduler shut down")


async def _send_followup_email(recipient: str, category: str, message_id: str) -> None:
    """Job function executed by the scheduler when the follow-up is due."""
    from src.services.email_sender import send_email

    followup_messages = {
        EmailCategory.REFUND: (
            "Following up on your refund request",
            "Hi,\n\nWe wanted to follow up on your recent refund request. "
            "Your refund should have been processed by now. Please let us know "
            "if you haven't received it yet.\n\nBest regards,\nSupport Team",
        ),
        EmailCategory.BILLING: (
            "Following up on your billing inquiry",
            "Hi,\n\nWe wanted to check in about your recent billing question. "
            "Is everything resolved to your satisfaction? Feel free to reply if "
            "you have any further concerns.\n\nBest regards,\nSupport Team",
        ),
        EmailCategory.TECHNICAL: (
            "Following up on your technical issue",
            "Hi,\n\nWe wanted to check if the technical issue you reported has "
            "been resolved. If you're still experiencing problems, please don't "
            "hesitate to reach out.\n\nBest regards,\nSupport Team",
        ),
        EmailCategory.COMPLAINT: (
            "Following up on your feedback",
            "Hi,\n\nWe wanted to personally follow up on the concern you raised. "
            "Your feedback is important to us and we want to make sure your "
            "experience has improved. Please let us know how we can help.\n\n"
            "Best regards,\nSupport Team",
        ),
    }

    subject, body = followup_messages.get(
        category,
        ("Following up on your inquiry", "Hi,\n\nJust checking in on your recent inquiry.\n\nBest regards,\nSupport Team"),
    )

    await send_email(recipient=recipient, subject=subject, body=body)
    logger.info("Follow-up sent to %s for message %s (category: %s)", recipient, message_id, category)


async def schedule_followup_task(
    email_sender: str,
    category: str,
    message_id: str,
) -> Optional[str]:
    """Schedule a follow-up email based on category.

    Returns the APScheduler job ID, or None if category doesn't need follow-up.
    """
    days = FOLLOWUP_DAYS.get(category)
    if days is None:
        return None

    run_at = datetime.now(timezone.utc) + timedelta(days=days)
    job_id = f"followup-{message_id}"

    scheduler = get_scheduler()
    scheduler.add_job(
        _send_followup_email,
        trigger="date",
        run_date=run_at,
        id=job_id,
        kwargs={"recipient": email_sender, "category": category, "message_id": message_id},
        replace_existing=True,
    )

    logger.info(
        "Follow-up scheduled for %s on %s (job: %s)",
        email_sender,
        run_at.strftime("%Y-%m-%d %H:%M UTC"),
        job_id,
    )
    return job_id
