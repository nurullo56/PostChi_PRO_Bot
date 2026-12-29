import asyncio
import logging
import time

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from app.repositories.schedule_repo import ScheduleRepository

logger = logging.getLogger(__name__)


async def notify(bot: Bot, user_id: int, text: str) -> None:
    try:
        await bot.send_message(user_id, text)
    except TelegramAPIError:
        logger.warning("Xabar yuborilmadi: %s", user_id)


async def tick(bot: Bot, repo: ScheduleRepository) -> None:
    now = int(time.time())
    for job in await repo.expired(now):
        try:
            await bot.delete_message(job["chat_id"], job["sent_id"])
        except TelegramAPIError as error:
            await notify(bot, job["user_id"],
                         f"#{job['id']} o'chirilmadi: {error}")
        await repo.set_status(job["id"], "done")

    while job := await repo.next_due(now):
        await repo.set_status(job["id"], "sending")
        try:
            sent = await bot.copy_message(
                job["chat_id"], job["user_id"], job["source_id"])
        except TelegramAPIError as error:
            await repo.set_status(job["id"], "failed")
            await notify(bot, job["user_id"],
                         f"#{job['id']} joylanmadi: {error}")
        else:
            await repo.mark_sent(job["id"], sent.message_id, now)


async def run_scheduler(bot: Bot, repo: ScheduleRepository) -> None:
    while True:
        try:
            await tick(bot, repo)
        except Exception:
            logger.exception("Scheduler xatosi")
        await asyncio.sleep(20)
