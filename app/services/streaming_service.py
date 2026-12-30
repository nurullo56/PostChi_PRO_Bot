import asyncio
import logging
from typing import AsyncGenerator, Iterator, Union

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.methods import TelegramMethod

logger = logging.getLogger(__name__)


class SendMessageDraft(TelegramMethod[bool]):
    """Telegram Bot API v10.1+ dagi sendMessageDraft metodi.

    Jonli matn oqimi (streaming), 'O'ylayapman' (Thinking...) animatsiyasi
    va 'Stop' tugmasini chiqarish uchun xizmat qiladi.
    """

    __returning__ = bool
    __api_method__ = "sendMessageDraft"

    chat_id: int | str
    draft_id: int
    text: str = ""
    can_stop: bool = True


async def show_thinking_draft(
    bot: Bot,
    chat_id: int | str,
    draft_id: int = 1,
    text: str = "🌟 Oʻylayapman...",
    can_stop: bool = True,
) -> bool:
    """Telegramda 'O'ylayapman' (Thinking...) animatsiyasini chiqaradi."""
    try:
        return await bot(
            SendMessageDraft(
                chat_id=chat_id,
                draft_id=draft_id,
                text=text,
                can_stop=can_stop,
            )
        )
    except TelegramAPIError as exc:
        logger.debug("Thinking draft yuborishda xatolik (e'tiborsiz qoldirildi): %s", exc)
        return False
    except Exception as exc:
        logger.debug("Thinking draft kutilmagan xatolik: %s", exc)
        return False


async def update_message_draft(
    bot: Bot,
    chat_id: int | str,
    draft_id: int,
    text: str,
    can_stop: bool = True,
) -> bool:
    """Yaratilgan draft xabariga yangi matnni uzatadi (streaming davomi)."""
    try:
        return await bot(
            SendMessageDraft(
                chat_id=chat_id,
                draft_id=draft_id,
                text=text,
                can_stop=can_stop,
            )
        )
    except TelegramAPIError as exc:
        logger.debug("Draft yangilashda Telegram xatosi: %s", exc)
        return False
    except Exception as exc:
        logger.debug("Draft yangilashda xatolik: %s", exc)
        return False
