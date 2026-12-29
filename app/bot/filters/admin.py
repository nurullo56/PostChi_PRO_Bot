from aiogram.filters import Filter
from aiogram.types import CallbackQuery, Message

from app.repositories.users_repo import ADMINS


class IsAdmin(Filter):
    async def __call__(self, event: Message | CallbackQuery) -> bool:
        user = event.from_user
        return bool(user and user.id in ADMINS)


DEFAULT_ADMINS = ADMINS

__all__ = ["IsAdmin", "DEFAULT_ADMINS"]
