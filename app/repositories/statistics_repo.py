from typing import Any

import aiosqlite

LATEST_POSTS = """
SELECT message_id, posted_at, views, forwards, reactions FROM (
    SELECT *, row_number() OVER (
        PARTITION BY message_id ORDER BY taken_at DESC) AS n
    FROM post_snapshots WHERE channel_id = ?)
WHERE n = 1 ORDER BY message_id DESC LIMIT 100
"""


class StatisticsRepository:
    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def _all(self, sql: str, *args: Any) -> list[dict[str, Any]]:
        return [dict(r) for r in await self._db.execute_fetchall(sql, args)]

    async def channels(self) -> list[dict[str, Any]]:
        return await self._all("SELECT id, chat_ref FROM channels")

    async def user_channels(self, user_id: int) -> list[dict[str, Any]]:
        return await self._all(
            "SELECT c.id, c.title FROM channels c JOIN channel_admins a "
            "ON a.channel_id = c.id WHERE a.user_id = ?", user_id)

    async def save_members(self, channel_id: int, at: str, count: int) -> None:
        await self._db.execute(
            "INSERT OR REPLACE INTO member_snapshots VALUES (?, ?, ?)",
            (channel_id, at, count))

    async def save_posts(self, rows: list[tuple]) -> None:
        await self._db.executemany(
            "INSERT OR REPLACE INTO post_snapshots VALUES (?,?,?,?,?,?,?)",
            rows)

    async def report(self, channel_id: int) -> dict[str, Any]:
        return {
            "posts": await self._all(LATEST_POSTS, channel_id),
            "members": await self._all(
                "SELECT taken_at, members FROM member_snapshots "
                "WHERE channel_id = ? ORDER BY taken_at DESC LIMIT 720",
                channel_id),
            "gates": await self._all(
                "SELECT p.question, count(k.user_id) AS clicks, "
                "coalesce(sum(k.unlocked), 0) AS unlocked FROM posts p "
                "LEFT JOIN clicks k ON k.post_id = p.id "
                "WHERE p.channel_id = ? GROUP BY p.id ORDER BY p.id DESC",
                channel_id),
        }


StatsRepository = StatisticsRepository
