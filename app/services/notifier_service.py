import logging
from datetime import datetime, timedelta, timezone

from aiogram import Bot

from app.repositories.users_repo import ADMINS

TZ = timezone(timedelta(hours=5))


async def notify_admins(bot: Bot, text: str) -> None:
    """Barcha bot adminlariga xabar yuborish."""
    for admin_id in ADMINS:
        try:
            await bot.send_message(admin_id, text, parse_mode="HTML")
        except Exception as e:
            logging.warning(
                f"Admin {admin_id} ga xabar yuborishda xatolik: {e}"
            )


async def notify_bot_status(bot: Bot, status: str) -> None:
    """Bot ishga tushganda yoki to'xtatilganda adminlarga xabarnoma yuborish."""
    now_str = datetime.now(TZ).strftime("%d.%m.%Y %H:%M:%S")
    if status == "stopped":
        text = (
            "🛑 <b>PostChi PRO Bot to'xtatildi!</b>\n\n"
            f"🕒 <b>Vaqt:</b> <code>{now_str}</code> (Toshkent)\n"
            "⚠️ Bot faoliyati to'xtatildi yoki server o'chirildi."
        )
    elif status == "started":
        text = (
            "🟢 <b>PostChi PRO Bot ishga tushdi!</b>\n\n"
            f"🕒 <b>Vaqt:</b> <code>{now_str}</code> (Toshkent)\n"
            "✅ Barcha xizmatlar muvaffaqiyatli faollashtirildi."
        )
    else:
        text = f"ℹ️ <b>Bot holati:</b> {status}\n🕒 <code>{now_str}</code>"

    await notify_admins(bot, text)


__all__ = ["notify_admins", "notify_bot_status", "TZ"]
