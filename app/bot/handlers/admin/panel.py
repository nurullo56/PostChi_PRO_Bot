from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.admin.admin_kb import admin_panel_keyboard
from app.repositories.users_repo import ADMINS, UserRepository

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)


def check_admin(user_id: int) -> bool:
    return user_id in ADMINS


@router.message(Command("admin"))
@router.callback_query(F.data == "admin_panel")
async def admin_panel_handler(event: Message | CallbackQuery) -> None:
    user_id = event.from_user.id
    if not check_admin(user_id):
        if isinstance(event, CallbackQuery):
            await event.answer("Siz admin emassiz!", show_alert=True)
        else:
            await event.answer("Siz admin emassiz!")
        return

    text = (
        "👑 <b>Admin boshqaruv paneli</b>\n\n"
        "Kerakli bo'limni tanlang:"
    )
    kb = admin_panel_keyboard()

    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=kb, parse_mode="HTML")
        await event.answer()
    else:
        await event.answer(text, reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data == "admin_stats")
async def admin_stats_handler(query: CallbackQuery, users: UserRepository) -> None:
    if not check_admin(query.from_user.id):
        await query.answer("Siz admin emassiz!", show_alert=True)
        return

    stats = await users.get_admin_stats()
    text = (
        "📊 <b>Botning umumiy statistikasi:</b>\n\n"
        f"👥 <b>Foydalanuvchilar:</b> {stats['total_users']} ta\n"
        f"💎 <b>Pro tarifdagilar:</b> {stats['pro_users']} ta\n"
        f"📢 <b>Ulangan kanallar:</b> {stats['total_channels']} ta\n"
        f"📝 <b>Yaratilgan postlar:</b> {stats['total_posts']} ta\n"
    )
    await query.message.answer(text, reply_markup=admin_panel_keyboard(), parse_mode="HTML")
    await query.answer()
