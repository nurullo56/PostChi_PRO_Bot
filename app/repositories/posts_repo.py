import aiosqlite

from app.repositories.channels_repo import ChannelRepository
from app.repositories.referrals_repo import ReferralRepository
from app.repositories.users_repo import ADMINS, UserRepository


class PostRepository:
    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db
        self.users = UserRepository(db)
        self.channels = ChannelRepository(db)
        self.referrals = ReferralRepository(db)

    async def _one(self, sql: str, *args: object) -> aiosqlite.Row | None:
        async with self._db.execute(sql, args) as cursor:
            return await cursor.fetchone()

    # --- Post amallari (Viktorina va Kliklar) ---

    async def create(
        self, chat_id: int, ref: str, title: str, user_id: int,
        question: str, answer: str,
    ) -> int:
        row = await self._one(
            "INSERT INTO channels (chat_id, chat_ref, title) VALUES (?,?,?) "
            "ON CONFLICT (chat_id) DO UPDATE SET chat_ref = excluded.chat_ref,"
            " title = excluded.title RETURNING id", chat_id, ref, title)
        await self._db.execute(
            "INSERT OR IGNORE INTO channel_admins VALUES (?, ?)",
            (row["id"], user_id))
        post = await self._one(
            "INSERT INTO posts (channel_id, question, answer) "
            "VALUES (?,?,?) RETURNING id", row["id"], question, answer)
        return post["id"]

    async def delete(self, post_id: int) -> None:
        await self._db.execute("DELETE FROM posts WHERE id = ?", (post_id,))

    async def get(self, post_id: int) -> aiosqlite.Row | None:
        return await self._one(
            "SELECT p.answer, c.chat_id FROM posts p JOIN channels c "
            "ON c.id = p.channel_id WHERE p.id = ?", post_id)

    async def click(self, post_id: int, user_id: int, unlocked: bool) -> None:
        await self._db.execute(
            "INSERT INTO clicks VALUES (?,?,?) ON CONFLICT DO UPDATE "
            "SET unlocked = max(unlocked, excluded.unlocked)",
            (post_id, user_id, unlocked))

    # --- Qayta moslik uchun delegatsiya metodlari (Backward Compatibility) ---

    async def reserve(self, user_id: int, limit: int) -> str | None:
        return await self.users.reserve(user_id, limit)

    async def refund(self, user_id: int) -> None:
        await self.users.refund(user_id)

    async def add_payment(
        self, charge_id: str, user_id: int, stars: int, days: int
    ) -> None:
        await self.users.add_payment(charge_id, user_id, stars, days)

    async def get_all_user_ids(self) -> list[int]:
        return await self.users.get_all_user_ids()

    async def get_admin_stats(self) -> dict[str, int]:
        return await self.users.get_admin_stats()

    async def add_channel(
        self, user_id: int, chat_id: int, ref: str, title: str
    ) -> aiosqlite.Row:
        return await self.channels.add_channel(user_id, chat_id, ref, title)

    async def get_user_channels(self, user_id: int) -> list[aiosqlite.Row]:
        return await self.channels.get_user_channels(user_id)

    async def get_channel_by_id(self, channel_id: int) -> aiosqlite.Row | None:
        return await self.channels.get_channel_by_id(channel_id)

    async def save_referral_post(
        self, code: str, text: str, buttons_json: str
    ) -> None:
        await self.referrals.save_referral_post(code, text, buttons_json)

    async def get_referral_post(self, code: str) -> aiosqlite.Row | None:
        return await self.referrals.get_referral_post(code)


__all__ = ["PostRepository", "ADMINS"]
