import logging

from aiogram import Bot
from aiogram.types import BotCommand

BOT_SHORT_DESCRIPTION = (
    "Kanallar uchun interaktiv viktorinalar, alertli testlar va rejalashtirilgan postlar yaratuvchi PRO bot 📨"
)

BOT_DESCRIPTION = (
    "📨 PostChi PRO — Kanalingiz faolligini oshiruvchi professional yordamchi bot!\n\n"
    "🎯 Asosiy imkoniyatlar:\n"
    "• 🧠 Interaktiv viktorinalar va Pop-up Alert javobli testlar\n"
    "• 🔐 Kanalga obuna bo'lishni talab qiluvchi kontent\n"
    "• 🔗 Ko'p tugmali yo'naltiruvchi postlar va inline ulashish\n"
    "• 📢 1-klikda kanal ulash va ro'yxatdan tezkor tanlash\n"
    "• ⏰ Postlarni rejalashtirish (top va lenta boshqaruvi)\n"
    "• 📊 Kanallar analitikasi va veb-boshqaruv paneli\n\n"
    "Boshlash uchun pastdagi «Boshlash» tugmasini bosing 👇"
)

BOT_COMMANDS = [
    BotCommand(command="start", description="Botni ishga tushirish va bosh menyu"),
    BotCommand(command="newpost", description="Alert javobli viktorina/test posti yaratish"),
    BotCommand(command="aiquiz", description="Gemini AI orqali kanalga viktorina yaratish"),
    BotCommand(command="consult", description="Yangi kanal ochish, nom, logo va post g'oyalari (AI)"),
    BotCommand(command="linkpost", description="Ko'p tugmali yo'naltiruvchi post yaratish"),
    BotCommand(command="channels", description="Mening kanallarim va yangi kanal qo'shish"),
    BotCommand(command="post", description="Postni ma'lum vaqtga rejalashtirish"),
    BotCommand(command="queue", description="Rejalashtirilgan postlar navbati"),
    BotCommand(command="del", description="Rejadagi postni bekor qilish"),
    BotCommand(command="buy", description="Pro tarifga obuna bo'lish"),
    BotCommand(command="panel", description="Veb-analitika paneliga kirish"),
    BotCommand(command="cancel", description="Amaldagi jarayonni bekor qilish"),
]


async def setup_bot_profile(bot: Bot) -> None:
    """Botning Bio, Description va menyu buyruqlarini Telegram serverida avtomatik o'rnatish."""
    try:
        await bot.set_my_short_description(short_description=BOT_SHORT_DESCRIPTION)
        await bot.set_my_description(description=BOT_DESCRIPTION)
        await bot.set_my_commands(commands=BOT_COMMANDS)
        logging.info("Bot profili (Bio, Description, Commands) muvaffaqiyatli yangilandi.")
    except Exception as e:
        logging.warning(f"Bot profili va buyruqlarini sozlashda xatolik: {e}")


__all__ = [
    "BOT_SHORT_DESCRIPTION",
    "BOT_DESCRIPTION",
    "BOT_COMMANDS",
    "setup_bot_profile",
]
