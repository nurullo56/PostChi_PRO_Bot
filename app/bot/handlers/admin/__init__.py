from aiogram import Router

from app.bot.filters.admin import IsAdmin
from app.bot.handlers.admin.broadcast import router as broadcast_router
from app.bot.handlers.admin.panel import router as panel_router

admin_router = Router()
admin_router.message.filter(IsAdmin())
admin_router.callback_query.filter(IsAdmin())

admin_router.include_router(panel_router)
admin_router.include_router(broadcast_router)

__all__ = ["admin_router"]
