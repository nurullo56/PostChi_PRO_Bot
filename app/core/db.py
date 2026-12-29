from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import aiosqlite

SCHEMA = """
PRAGMA journal_mode = WAL;
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, free_used INTEGER NOT NULL DEFAULT 0,
    paid_until INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS channels (
    id INTEGER PRIMARY KEY, chat_id INTEGER NOT NULL UNIQUE,
    chat_ref TEXT NOT NULL, title TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS channel_admins (
    channel_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
    PRIMARY KEY (channel_id, user_id));
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY, channel_id INTEGER NOT NULL,
    question TEXT NOT NULL, answer TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS clicks (
    post_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
    unlocked INTEGER NOT NULL, PRIMARY KEY (post_id, user_id));
CREATE TABLE IF NOT EXISTS payments (
    charge_id TEXT PRIMARY KEY, user_id INTEGER NOT NULL,
    stars INTEGER NOT NULL, days INTEGER NOT NULL);
CREATE TRIGGER IF NOT EXISTS extend_plan AFTER INSERT ON payments BEGIN
    INSERT OR IGNORE INTO users (id) VALUES (NEW.user_id);
    UPDATE users SET paid_until =
        max(paid_until, unixepoch()) + NEW.days * 86400
    WHERE id = NEW.user_id;
END;
CREATE TABLE IF NOT EXISTS member_snapshots (
    channel_id INTEGER NOT NULL, taken_at TEXT NOT NULL,
    members INTEGER NOT NULL, PRIMARY KEY (channel_id, taken_at));
CREATE TABLE IF NOT EXISTS post_snapshots (
    channel_id INTEGER NOT NULL, message_id INTEGER NOT NULL,
    taken_at TEXT NOT NULL, posted_at TEXT NOT NULL,
    views INTEGER NOT NULL, forwards INTEGER NOT NULL,
    reactions INTEGER NOT NULL,
    PRIMARY KEY (channel_id, message_id, taken_at));
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL,
    chat_id INTEGER NOT NULL, source_id INTEGER NOT NULL,
    publish_at INTEGER NOT NULL, top_hours INTEGER NOT NULL,
    life_hours INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
    sent_id INTEGER, top_until INTEGER, delete_at INTEGER);
CREATE INDEX IF NOT EXISTS jobs_status ON jobs (status, publish_at);
CREATE TABLE IF NOT EXISTS interactive_buttons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    button_text TEXT NOT NULL,
    alert_text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS referral_posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    text TEXT NOT NULL,
    buttons_json TEXT NOT NULL DEFAULT '[]');
"""


@asynccontextmanager
async def connect(path: str) -> AsyncIterator[aiosqlite.Connection]:
    async with aiosqlite.connect(path, isolation_level=None) as db:
        db.row_factory = aiosqlite.Row
        await db.execute("PRAGMA busy_timeout = 5000")
        await db.executescript(SCHEMA)
        yield db
