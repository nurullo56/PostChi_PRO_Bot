import asyncio
import logging
from urllib.parse import urlsplit

import uvicorn
from aiogram import Bot, Dispatcher
from telethon import TelegramClient

from app.bot.handlers import main_router
from app.core.config import Settings
from app.core.db import connect
from app.repositories import (
    ChannelRepository,
    LinkRepository,
    PostRepository,
    ReferralRepository,
    ScheduleRepository,
    StatisticsRepository,
    UserRepository,
)
from app.services.analytics_service import run_collector
from app.services.bot_profile_service import setup_bot_profile
from app.services.notifier_service import notify_bot_status
from app.services.scheduler_service import run_scheduler
from app.web.api import create_app


async def main() -> None:
    settings = Settings.from_env()
    async with connect(settings.db_path) as db:
        statistics = StatisticsRepository(db)
        schedule = ScheduleRepository(db)
        await schedule.init()
        links = LinkRepository(db)
        await links.init()
        users = UserRepository(db)
        channels = ChannelRepository(db)
        referrals = ReferralRepository(db)
        posts = PostRepository(db)
        client = None
        if settings.api_id:
            client = TelegramClient(
                "collector", settings.api_id, settings.api_hash)
            await client.start()

        dispatcher = Dispatcher(
            posts=posts,
            users=users,
            channels=channels,
            referrals=referrals,
            schedule=schedule,
            links=links,
            statistics=statistics,
            stats=statistics,
            settings=settings,
        )
        dispatcher.include_router(main_router)
        url = urlsplit(settings.web_url)
        local = url.hostname in ("127.0.0.1", "localhost")
        server = uvicorn.Server(uvicorn.Config(
            create_app(settings, statistics),
            host="127.0.0.1", port=(url.port or 8000) if local else 8000,
            access_log=False))

        async with Bot(settings.bot_token) as bot:
            await setup_bot_profile(bot)
            await notify_bot_status(bot, "started")
            try:
                async with asyncio.TaskGroup() as tasks:
                    background = [tasks.create_task(run_scheduler(bot, schedule))]
                    if client:
                        background.append(tasks.create_task(
                            run_collector(client, statistics, settings)))
                    background.append(tasks.create_task(
                        dispatcher.start_polling(bot, handle_signals=False)))
                    await server.serve()  # Ctrl+C shu yerda ushlanadi
                    for task in background:
                        task.cancel()
            except (KeyboardInterrupt, SystemExit, Exception) as exc:
                logging.info(f"Bot to'xtatilmoqda: {exc}")
            finally:
                await notify_bot_status(bot, "stopped")
        if client:
            await client.disconnect()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    asyncio.run(main())
