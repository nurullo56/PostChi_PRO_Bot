import aiosqlite


class ReferralRepository:
    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def _one(self, sql: str, *args: object) -> aiosqlite.Row | None:
        async with self._db.execute(sql, args) as cursor:
            return await cursor.fetchone()

    async def save_referral_post(
        self, code: str, text: str, buttons_json: str
    ) -> None:
        await self._db.execute(
            "INSERT OR REPLACE INTO referral_posts (code, text, buttons_json) "
            "VALUES (?, ?, ?)",
            (code, text, buttons_json))

    async def get_referral_post(self, code: str) -> aiosqlite.Row | None:
        return await self._one(
            "SELECT code, text, buttons_json FROM referral_posts WHERE code = ?",
            code)
