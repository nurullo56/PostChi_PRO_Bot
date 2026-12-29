import aiosqlite


class ChannelRepository:
    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def _one(self, sql: str, *args: object) -> aiosqlite.Row | None:
        async with self._db.execute(sql, args) as cursor:
            return await cursor.fetchone()

    async def add_channel(
        self, user_id: int, chat_id: int, ref: str, title: str
    ) -> aiosqlite.Row:
        row = await self._one(
            "INSERT INTO channels (chat_id, chat_ref, title) VALUES (?,?,?) "
            "ON CONFLICT (chat_id) DO UPDATE SET chat_ref = excluded.chat_ref,"
            " title = excluded.title RETURNING id, chat_id, chat_ref, title",
            chat_id, ref, title)
        await self._db.execute(
            "INSERT OR IGNORE INTO channel_admins VALUES (?, ?)",
            (row["id"], user_id))
        return row

    async def get_user_channels(self, user_id: int) -> list[aiosqlite.Row]:
        return list(await self._db.execute_fetchall(
            "SELECT c.id, c.chat_id, c.chat_ref, c.title FROM channels c "
            "JOIN channel_admins ca ON ca.channel_id = c.id "
            "WHERE ca.user_id = ? ORDER BY c.title",
            (user_id,)))

    async def get_channel_by_id(self, channel_id: int) -> aiosqlite.Row | None:
        return await self._one(
            "SELECT id, chat_id, chat_ref, title FROM channels WHERE id = ?",
            channel_id)
