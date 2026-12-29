import os
import aiosqlite

ADMINS = {7293959501}
if env_admins := os.getenv("ADMIN_IDS"):
    ADMINS.update(int(i) for i in env_admins.split(",") if i.strip().isdecimal())


class UserRepository:
    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def _one(self, sql: str, *args: object) -> aiosqlite.Row | None:
        async with self._db.execute(sql, args) as cursor:
            return await cursor.fetchone()

    async def reserve(self, user_id: int, limit: int) -> str | None:
        """'paid', 'free' yoki limit tugagan bo'lsa None qaytaradi."""
        if user_id in ADMINS:
            return "paid"
        await self._db.execute(
            "INSERT OR IGNORE INTO users (id) VALUES (?)", (user_id,))
        if await self._one(
            "SELECT 1 FROM users WHERE id = ? AND paid_until > unixepoch()",
            user_id,
        ):
            return "paid"
        cursor = await self._db.execute(
            "UPDATE users SET free_used = free_used + 1 "
            "WHERE id = ? AND free_used < ?", (user_id, limit))
        return "free" if cursor.rowcount else None

    async def refund(self, user_id: int) -> None:
        await self._db.execute(
            "UPDATE users SET free_used = free_used - 1 WHERE id = ?",
            (user_id,))

    async def add_payment(
        self, charge_id: str, user_id: int, stars: int, days: int
    ) -> None:
        await self._db.execute(
            "INSERT OR IGNORE INTO payments VALUES (?,?,?,?)",
            (charge_id, user_id, stars, days))

    async def get_all_user_ids(self) -> list[int]:
        rows = await self._db.execute_fetchall("SELECT id FROM users")
        return [r["id"] for r in rows]

    async def get_admin_stats(self) -> dict[str, int]:
        total_users = (await self._one("SELECT count(*) as c FROM users"))["c"]
        pro_users = (await self._one("SELECT count(*) as c FROM users WHERE paid_until > unixepoch()"))["c"]
        total_channels = (await self._one("SELECT count(*) as c FROM channels"))["c"]
        total_posts = (await self._one("SELECT count(*) as c FROM posts"))["c"]
        return {
            "total_users": total_users,
            "pro_users": pro_users,
            "total_channels": total_channels,
            "total_posts": total_posts,
        }
