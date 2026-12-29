import html

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.user.channels_kb import my_channels_keyboard
from app.bot.states.user.channels_state import AddChannel
from app.repositories.channels_repo import ChannelRepository
from app.services.subscription_service import is_admin

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)


async def resolve_channel(
    bot: Bot, message: Message
) -> tuple[int, str, str] | None:
    """Xabar matni (@username, ID) yoki forward qilingan xabardan kanalni aniqlaydi va admin huquqlarini tekshiradi."""
    chat_id_or_ref = None
    if message.forward_from_chat:
        if message.forward_from_chat.type == ChatType.CHANNEL:
            chat_id_or_ref = message.forward_from_chat.id
    elif message.text:
        txt = message.text.strip()
        chat_id_or_ref = int(txt) if txt.lstrip("-").isdecimal() else txt

    if not chat_id_or_ref:
        return None

    try:
        chat = await bot.get_chat(chat_id_or_ref)
        if chat.type != ChatType.CHANNEL:
            return None
        allowed = (
            await is_admin(bot, chat.id, message.from_user.id)
            and await is_admin(bot, chat.id, bot.id)
        )
        if not allowed:
            return None
        ref = f"@{chat.username}" if chat.username else str(chat.id)
        return chat.id, ref, chat.title
    except TelegramAPIError:
        return None


@router.message(Command("channels"))
@router.callback_query(F.data == "btn_channels")
async def list_channels(event: Message | CallbackQuery, channels: ChannelRepository) -> None:
    user_id = event.from_user.id
    user_channels = await channels.get_user_channels(user_id)
    kb = my_channels_keyboard()

    if not user_channels:
        text = (
            "Sizda hali saqlangan kanallar yo'q.\n"
            "Post yaratishni tezlashtirish uchun kanalingizni qo'shib qo'ying 👇"
        )
    else:
        lines = [
            f"{i+1}. <b>{html.escape(c['title'])}</b> ({c['chat_ref']})"
            for i, c in enumerate(user_channels)
        ]
        text = "📢 <b>Sizning saqlangan kanallaringiz:</b>\n\n" + "\n".join(lines)

    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=kb, parse_mode="HTML")
        await event.answer()
    else:
        await event.answer(text, reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data == "btn_add_channel")
async def add_channel_start(query: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AddChannel.input)
    await query.message.answer(
        "<b>Kanal qo'shish:</b>\n\n"
        "1. Botni kanalingizga <b>admin</b> qiling.\n"
        "2. So'ng kanal <b>@username</b>ini, <b>-100... ID</b>sini yuboring yoki <b>kanaldan biror xabarni shu yerga uzating (forward qiling)</b>.",
        parse_mode="HTML")
    await query.answer()


@router.message(AddChannel.input)
async def add_channel_process(
    message: Message, state: FSMContext, bot: Bot, channels: ChannelRepository
) -> None:
    resolved = await resolve_channel(bot, message)
    if not resolved:
        await message.answer(
            "❌ Kanal topilmadi yoki siz va bot kanalda admin emassiz.\n\n"
            "Iltimos, botni kanalga admin qilib, so'ng @username yoki ID yuboring, yoki kanaldan biror xabarni shu yerga uzating (forward qiling).")
        return
    chat_id, ref, title = resolved
    await channels.add_channel(message.from_user.id, chat_id, ref, title)
    await state.clear()
    await message.answer(
        f"✅ Kanal muvaffaqiyatli saqlandi: <b>{html.escape(title)}</b> ({ref})!\n\n"
        f"Endi /newpost orqali post yaratayotganingizda ushbu kanalni bir marta bosish orqali tanlay olasiz.",
        parse_mode="HTML")
