"""Database repository for storing and retrieving emails and agent outputs."""

from datetime import datetime
from typing import Optional

import aiosqlite

from src.db.database import DATABASE_PATH


class EmailRepository:
    @staticmethod
    async def save_email(
        message_id: str,
        sender: str,
        subject: str,
        body: str,
    ) -> None:
        """Save an incoming email to the database."""
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute(
                """
                INSERT INTO emails (message_id, sender, subject, body)
                VALUES (?, ?, ?, ?)
                """,
                (message_id, sender, subject, body),
            )
            await db.commit()

    @staticmethod
    async def save_agent_output(
        message_id: str,
        category: str,
        priority: str,
        draft_response: str,
        requires_human_review: bool,
        reasoning: str,
        context: Optional[str] = None,
    ) -> None:
        """Save agent processing output for an email."""
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute(
                """
                INSERT OR REPLACE INTO agent_outputs
                (message_id, category, priority, draft_response, requires_human_review, reasoning, context)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    message_id,
                    category,
                    priority,
                    draft_response,
                    1 if requires_human_review else 0,
                    reasoning,
                    context,
                ),
            )
            await db.commit()

    @staticmethod
    async def get_inbox() -> list[dict]:
        """Get all emails with their agent outputs, sorted by newest first."""
        async with aiosqlite.connect(DATABASE_PATH) as db:
            db.row_factory = aiosqlite.Row

            cursor = await db.execute(
                """
                SELECT
                    e.id,
                    e.message_id,
                    e.sender,
                    e.subject,
                    e.body,
                    e.created_at,
                    a.category,
                    a.priority,
                    a.requires_human_review,
                    a.reasoning
                FROM emails e
                LEFT JOIN agent_outputs a ON e.message_id = a.message_id
                ORDER BY e.created_at DESC
                """
            )
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    async def get_email_detail(message_id: str) -> Optional[dict]:
        """Get detailed view of a single email with agent output."""
        async with aiosqlite.connect(DATABASE_PATH) as db:
            db.row_factory = aiosqlite.Row

            cursor = await db.execute(
                """
                SELECT
                    e.id,
                    e.message_id,
                    e.sender,
                    e.subject,
                    e.body,
                    e.created_at,
                    a.category,
                    a.priority,
                    a.draft_response,
                    a.requires_human_review,
                    a.reasoning,
                    a.context,
                    a.processed_at
                FROM emails e
                LEFT JOIN agent_outputs a ON e.message_id = a.message_id
                WHERE e.message_id = ?
                """,
                (message_id,),
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    async def delete_email(message_id: str) -> bool:
        """Delete an email and its associated output."""
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute("DELETE FROM human_reviews WHERE message_id = ?", (message_id,))
            await db.execute("DELETE FROM agent_outputs WHERE message_id = ?", (message_id,))
            await db.execute("DELETE FROM emails WHERE message_id = ?", (message_id,))
            await db.commit()
            return True

    @staticmethod
    async def save_human_review(
        message_id: str,
        decision: str,
        reviewer_note: Optional[str] = None,
    ) -> None:
        """Save a human review decision (approve / reject) for a flagged email."""
        async with aiosqlite.connect(DATABASE_PATH) as db:
            await db.execute(
                """
                INSERT OR REPLACE INTO human_reviews (message_id, decision, reviewer_note)
                VALUES (?, ?, ?)
                """,
                (message_id, decision, reviewer_note),
            )
            await db.commit()

    @staticmethod
    async def get_human_review(message_id: str) -> Optional[dict]:
        async with aiosqlite.connect(DATABASE_PATH) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM human_reviews WHERE message_id = ?", (message_id,)
            )
            row = await cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    async def list_pending_reviews() -> list[dict]:
        """Return emails flagged for human review that have not yet been reviewed."""
        async with aiosqlite.connect(DATABASE_PATH) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                """
                SELECT e.message_id, e.sender, e.subject, e.body, e.created_at,
                       a.category, a.priority, a.draft_response, a.reasoning
                FROM emails e
                JOIN agent_outputs a ON e.message_id = a.message_id
                LEFT JOIN human_reviews hr ON e.message_id = hr.message_id
                WHERE a.requires_human_review = 1
                  AND hr.message_id IS NULL
                ORDER BY e.created_at DESC
                """
            )
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]
