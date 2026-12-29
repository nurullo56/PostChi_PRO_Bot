from aiogram import Router

from app.bot.handlers.admin import admin_router
from app.bot.handlers.user import user_router

main_router = Router()
main_router.include_router(admin_router)
main_router.include_router(user_router)

router = main_router

__all__ = ["main_router", "router"]
