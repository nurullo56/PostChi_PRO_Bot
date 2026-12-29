import asyncio

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.admin.admin_kb import admin_panel_keyboard
from app.bot.states.admin.broadcast_state import Broadcast
from app.repositories.users_repo import ADMINS, UserRepository

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)


def check_admin(user_id: int) -> bool:
    return user_id in ADMINS


@router.callback_query(F.data == "admin_broadcast")
async def start_broadcast(query: CallbackQuery, state: FSMContext) -> None:
    if not check_admin(query.from_user.id):
        await query.answer("Siz admin emassiz!", show_alert=True)
        return

    await state.set_state(Broadcast.message)
    await query.message.answer(
        "📢 <b>Foydalanuvchilarga xabar tarqatish:</b>\n\n"
        "Barcha foydalanuvchilarga yuborilishi kerak bo'lgan xabarni yuboring (matn, rasm yoki video).\n"
        "Bekor qilish uchun /cancel buyrug'ini bering.",
        parse_mode="HTML")
    await query.answer()


@router.message(Broadcast.message)
async def process_broadcast(
    message: Message, state: FSMContext, bot: Bot, users: UserRepository
) -> None:
    if not check_admin(message.from_user.id):
        return

    await state.clear()
    user_ids = await users.get_all_user_ids()

    if not user_ids:
        await message.answer("Bazada foydalanuvchilar topilmadi.")
        return

    status_msg = await message.answer(
        f"⏳ <b>Xabar tarqatish boshlandi...</b>\nJami foydalanuvchilar: {len(user_ids)} ta",
        parse_mode="HTML")

    success = 0
    failed = 0

    for uid in user_ids:
        try:
            await bot.copy_message(uid, message.chat.id, message.message_id)
            success += 1
            await asyncio.sleep(0.05)  # Telegram limits
        except TelegramAPIError:
            failed += 1

    await status_msg.edit_text(
        f"✅ <b>Xabar tarqatish yakunlandi!</b>\n\n"
        f"✔️ Muvaffaqiyatli: {success} ta\n"
        f"❌ Yuborilmadi (bloklaganlar): {failed} ta",
        reply_markup=admin_panel_keyboard(),
        parse_mode="HTML")
