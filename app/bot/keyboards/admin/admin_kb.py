from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def admin_panel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📊 Bot statistikasi", callback_data="admin_stats"),
            InlineKeyboardButton(
                text="📢 Xabar tarqatish", callback_data="admin_broadcast"),
        ],
        [
            InlineKeyboardButton(
                text="🔙 Bosh menyuga qaytish", callback_data="btn_start"),
        ],
    ])


__all__ = ["admin_panel_keyboard"]
