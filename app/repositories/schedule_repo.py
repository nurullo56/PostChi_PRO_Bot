import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL,
    chat_id INTEGER NOT NULL, source_id INTEGER NOT NULL,
    publish_at INTEGER NOT NULL, top_hours INTEGER NOT NULL,
    life_hours INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
    sent_id INTEGER, top_until INTEGER, delete_at INTEGER);
CREATE INDEX IF NOT EXISTS jobs_status ON jobs (status, publish_at);
"""


class ScheduleRepository:
    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def init(self) -> None:
        await self._db.executescript(SCHEMA)

    async def add(
        self, user_id: int, chat_id: int, source_id: int,
        publish_at: int, top: int, life: int,
    ) -> None:
        await self._db.execute(
            "INSERT INTO jobs (user_id, chat_id, source_id, publish_at, "
            "top_hours, life_hours) VALUES (?,?,?,?,?,?)",
            (user_id, chat_id, source_id, publish_at, top, life))

    async def next_due(self, now: int) -> aiosqlite.Row | None:
        """Kanali reklama "top"ida bo'lmagan eng eski navbatdagi post."""
        async with self._db.execute(
            "SELECT * FROM jobs j WHERE status = 'pending' "
            "AND publish_at <= ? AND NOT EXISTS (SELECT 1 FROM jobs t "
            "WHERE t.chat_id = j.chat_id AND t.status = 'sent' "
            "AND t.top_until > ?) ORDER BY publish_at, id LIMIT 1",
            (now, now),
        ) as cursor:
            return await cursor.fetchone()

    async def set_status(self, job_id: int, status: str) -> None:
        await self._db.execute(
            "UPDATE jobs SET status = ? WHERE id = ?", (status, job_id))

    async def mark_sent(self, job_id: int, sent_id: int, now: int) -> None:
        await self._db.execute(
            "UPDATE jobs SET status = 'sent', sent_id = ?1, "
            "top_until = ?2 + top_hours * 3600, "
            "delete_at = CASE WHEN life_hours > 0 "
            "THEN ?2 + life_hours * 3600 END WHERE id = ?3",
            (sent_id, now, job_id))

    async def expired(self, now: int) -> list[aiosqlite.Row]:
        return list(await self._db.execute_fetchall(
            "SELECT * FROM jobs WHERE status = 'sent' AND delete_at <= ?",
            (now,)))

    async def pending(self, user_id: int) -> list[aiosqlite.Row]:
        return list(await self._db.execute_fetchall(
            "SELECT * FROM jobs WHERE user_id = ? AND status = 'pending' "
            "ORDER BY publish_at LIMIT 30", (user_id,)))

    async def cancel(self, job_id: int, user_id: int) -> bool:
        cursor = await self._db.execute(
            "DELETE FROM jobs WHERE id = ? AND user_id = ? "
            "AND status = 'pending'", (job_id, user_id))
        return cursor.rowcount > 0
