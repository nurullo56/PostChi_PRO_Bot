from aiogram import Bot
from aiogram.enums import ChatMemberStatus as Status
from aiogram.exceptions import TelegramAPIError

ADMINS = {Status.CREATOR, Status.ADMINISTRATOR}


async def is_member(bot: Bot, chat_id: int, user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id, user_id)
    except TelegramAPIError:
        return False
    if member.status == Status.RESTRICTED:
        return member.is_member
    return member.status in ADMINS | {Status.MEMBER}


async def is_admin(bot: Bot, chat_id: int, user_id: int) -> bool:
    return (await bot.get_chat_member(chat_id, user_id)).status in ADMINS
