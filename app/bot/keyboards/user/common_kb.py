from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo


def start_keyboard(is_admin: bool = False) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(
            text="✍️ Kanal uchun post (Majburiy obuna)", callback_data="btn_newpost")],
        [InlineKeyboardButton(
            text="🤖 AI Viktorina (Gemini)", callback_data="btn_aiquiz")],
        [InlineKeyboardButton(
            text="💡 Yangi kanal maslahatchisi (Gemini)", callback_data="btn_consult")],
        [InlineKeyboardButton(
            text="🔗 Yo'naltiruvchi post yaratish", callback_data="btn_linkpost")],
        [
            InlineKeyboardButton(
                text="📢 Kanallarim", callback_data="btn_channels"),
            InlineKeyboardButton(
                text="➕ Kanal qo'shish", callback_data="btn_add_channel"),
        ],
        [
            InlineKeyboardButton(
                text="💎 Pro tarif", callback_data="btn_buy"),
            InlineKeyboardButton(
                text="📊 Statistika", callback_data="btn_panel"),
        ],
    ]
    if is_admin:
        rows.append([
            InlineKeyboardButton(
                text="👑 Admin panel", callback_data="admin_panel")
        ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def panel_keyboard(url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📊 Veb-panelni ochish (WebApp)",
                web_app=WebAppInfo(url=url),
            )
        ],
        [
            InlineKeyboardButton(
                text="🌐 Brauzerda ochish",
                url=url,
            )
        ],
    ])


__all__ = ["start_keyboard", "panel_keyboard"]
