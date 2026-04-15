"""SQLite database initialization and connection."""

import aiosqlite
from pathlib import Path


DATABASE_PATH = "data/emails.db"


async def init_db():
    """Initialize the database with tables if they don't exist."""
    db_path = Path(DATABASE_PATH)
    db_path.parent.mkdir(exist_ok=True)

    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT UNIQUE,
                sender TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS agent_outputs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT UNIQUE,
                category TEXT,
                priority TEXT,
                draft_response TEXT,
                requires_human_review INTEGER DEFAULT 0,
                reasoning TEXT,
                context TEXT,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (message_id) REFERENCES emails(message_id)
            )
            """
        )

        await db.execute(
            """
            CREATE TABLE IF NOT EXISTS human_reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT UNIQUE,
                decision TEXT NOT NULL,
                reviewer_note TEXT,
                reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (message_id) REFERENCES emails(message_id)
            )
            """
        )

        # Create index for faster lookups
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_message_id ON emails(message_id)"
        )
        await db.execute(
            "CREATE INDEX IF NOT EXISTS idx_created_at ON emails(created_at DESC)"
        )

        await db.commit()


async def get_db():
    """Get database connection."""
    return await aiosqlite.connect(DATABASE_PATH)
