from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.user.common_kb import start_keyboard
from app.repositories.users_repo import ADMINS

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)


@router.message(CommandStart())
@router.callback_query(F.data == "btn_start")
async def start_handler(event: Message | CallbackQuery) -> None:
    user_id = event.from_user.id
    is_admin_user = user_id in ADMINS
    kb = start_keyboard(is_admin=is_admin_user)

    text = (
        "Assalomu alaykum! <b>PostChi Bot</b>ga xush kelibsiz.\n\n"
        "Kerakli bo'limni tanlang:\n"
        "1️⃣ <b>/newpost</b> — Kanal uchun post (savol-javob / majburiy obuna)\n"
        "2️⃣ <b>/linkpost</b> — Yo'naltiruvchi post (reklama havolasi bilan)\n"
        "3️⃣ <b>/channels</b> — Kanallarni boshqarish\n"
        "4️⃣ <b>/buy</b> — Pro tarif\n"
        "5️⃣ <b>/panel</b> — Statistika paneli\n"
        "/cancel — Bekor qilish"
    )

    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=kb, parse_mode="HTML")
        await event.answer()
    else:
        await event.answer(text, reply_markup=kb, parse_mode="HTML")


@router.message(Command("cancel"))
async def cancel_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("Bekor qilindi.")
