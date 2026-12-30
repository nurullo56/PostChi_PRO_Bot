from aiogram import Router

from app.bot.handlers.user.ai_quiz import router as ai_quiz_router
from app.bot.handlers.user.billing import router as billing_router
from app.bot.handlers.user.channel_consult import router as channel_consult_router
from app.bot.handlers.user.channels import router as channels_router
from app.bot.handlers.user.inline import router as inline_router
from app.bot.handlers.user.link_posts import router as link_posts_router
from app.bot.handlers.user.quiz_posts import router as quiz_posts_router
from app.bot.handlers.user.schedule import router as schedule_router
from app.bot.handlers.user.start import router as start_router

user_router = Router()
user_router.include_router(start_router)
user_router.include_router(ai_quiz_router)
user_router.include_router(channel_consult_router)
user_router.include_router(channels_router)
user_router.include_router(quiz_posts_router)
user_router.include_router(link_posts_router)
user_router.include_router(schedule_router)
user_router.include_router(billing_router)
user_router.include_router(inline_router)

__all__ = ["user_router"]
