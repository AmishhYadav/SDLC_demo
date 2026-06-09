"""Database setup with aiosqlite."""

import aiosqlite
import os

DATABASE_PATH = os.getenv("DATABASE_PATH", "sdlc_demo.db")


async def get_db():
    """Yield an aiosqlite connection."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        db.row_factory = aiosqlite.Row
        yield db


async def init_db():
    """Create tables if they don't exist."""
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ado_story_id TEXT NOT NULL,
                ado_story_title TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                generated_code TEXT,
                github_branch TEXT,
                github_pr_url TEXT,
                security_score REAL,
                security_findings TEXT,
                design_artifacts TEXT,
                approval_status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.commit()
