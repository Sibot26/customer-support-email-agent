"""Dashboard metrics endpoint."""

from fastapi import APIRouter, Depends

from src.core.auth import require_auth
from src.db.database import DATABASE_PATH
import aiosqlite

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("")
async def get_metrics(_: str = Depends(require_auth)):
    """Return aggregated stats for the dashboard."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row

        # Total emails
        cur = await db.execute("SELECT COUNT(*) as total FROM emails")
        total_emails = (await cur.fetchone())["total"]

        # Emails by category
        cur = await db.execute(
            "SELECT category, COUNT(*) as count FROM agent_outputs WHERE category IS NOT NULL GROUP BY category ORDER BY count DESC"
        )
        by_category = [dict(r) for r in await cur.fetchall()]

        # Emails by priority
        cur = await db.execute(
            "SELECT priority, COUNT(*) as count FROM agent_outputs WHERE priority IS NOT NULL GROUP BY priority ORDER BY count DESC"
        )
        by_priority = [dict(r) for r in await cur.fetchall()]

        # Pending human reviews
        cur = await db.execute(
            """SELECT COUNT(*) as count FROM agent_outputs a
               LEFT JOIN human_reviews hr ON a.message_id = hr.message_id
               WHERE a.requires_human_review = 1 AND hr.message_id IS NULL"""
        )
        pending_reviews = (await cur.fetchone())["count"]

        # Total reviewed
        cur = await db.execute("SELECT COUNT(*) as count FROM human_reviews")
        total_reviewed = (await cur.fetchone())["count"]

        # Approved vs rejected
        cur = await db.execute(
            "SELECT decision, COUNT(*) as count FROM human_reviews GROUP BY decision"
        )
        review_decisions = {r["decision"]: r["count"] for r in await cur.fetchall()}

        # Emails per day (last 14 days)
        cur = await db.execute(
            """SELECT DATE(created_at) as date, COUNT(*) as count
               FROM emails
               WHERE created_at >= DATE('now', '-14 days')
               GROUP BY DATE(created_at)
               ORDER BY date ASC"""
        )
        emails_per_day = [dict(r) for r in await cur.fetchall()]

        # Auto-sent vs flagged for review
        cur = await db.execute(
            "SELECT requires_human_review, COUNT(*) as count FROM agent_outputs GROUP BY requires_human_review"
        )
        review_split = {("flagged" if r["requires_human_review"] else "auto_sent"): r["count"]
                        for r in await cur.fetchall()}

    return {
        "total_emails": total_emails,
        "pending_reviews": pending_reviews,
        "total_reviewed": total_reviewed,
        "review_decisions": review_decisions,
        "auto_sent": review_split.get("auto_sent", 0),
        "flagged": review_split.get("flagged", 0),
        "by_category": by_category,
        "by_priority": by_priority,
        "emails_per_day": emails_per_day,
    }
