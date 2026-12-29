import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS interactive_buttons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    button_text TEXT NOT NULL,
    alert_text TEXT NOT NULL
);
"""


class LinkRepository:
    def __init__(self, db: aiosqlite.Connection) -> None:
        self._db = db

    async def init(self) -> None:
        await self._db.executescript(SCHEMA)

    async def add_button(
        self, chat_id: int, button_text: str, alert_text: str
    ) -> int:
        async with self._db.execute(
            "INSERT INTO interactive_buttons (chat_id, button_text, alert_text) "
            "VALUES (?, ?, ?) RETURNING id",
            (chat_id, button_text, alert_text),
        ) as cursor:
            row = await cursor.fetchone()
            return row["id"]

    async def get_button(self, button_id: int) -> aiosqlite.Row | None:
        async with self._db.execute(
            "SELECT chat_id, button_text, alert_text FROM interactive_buttons WHERE id = ?",
            (button_id,),
        ) as cursor:
            return await cursor.fetchone()
