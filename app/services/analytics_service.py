import asyncio
import logging
from datetime import UTC, datetime

from telethon import TelegramClient, functions
from telethon.errors import FloodWaitError, RPCError

from app.core.config import Settings
from app.repositories.statistics_repo import StatisticsRepository

logger = logging.getLogger(__name__)


async def run_collector(
    client: TelegramClient, repo: StatisticsRepository, settings: Settings
) -> None:
    while True:
        at = datetime.now(UTC).strftime("%Y-%m-%dT%H:00:00Z")
        try:
            await client.get_dialogs()
            for channel in await repo.channels():
                await _collect(client, repo, settings, channel, at)
        except FloodWaitError as error:
            await asyncio.sleep(error.seconds)
        except Exception:
            logger.exception("Yig'ishda xato")
        await asyncio.sleep(settings.interval)


async def _collect(
    client: TelegramClient, repo: StatisticsRepository,
    settings: Settings, channel: dict, at: str,
) -> None:
    ref = channel["chat_ref"]
    try:
        entity = await client.get_entity(
            int(ref) if ref.lstrip("-").isdecimal() else ref)
        full = await client(functions.channels.GetFullChannelRequest(entity))
        await repo.save_members(
            channel["id"], at, full.full_chat.participants_count)
        rows = [
            (channel["id"], m.id, at, m.date.isoformat(), m.views,
             m.forwards or 0,
             sum(r.count for r in m.reactions.results) if m.reactions else 0)
            async for m in client.iter_messages(
                entity, limit=settings.post_limit)
            if m.views is not None
        ]
        await repo.save_posts(rows)
    except (RPCError, ValueError) as error:
        if isinstance(error, FloodWaitError):
            raise
        logger.warning("%s o'qilmadi: %s", ref, error)
