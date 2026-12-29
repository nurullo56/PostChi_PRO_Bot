from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def channels_selection_keyboard(channels: list) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(
            text=f"📢 {ch['title']}", callback_data=f"ch_sel:{ch['id']}")]
        for ch in channels
    ]
    rows.append([InlineKeyboardButton(
        text="➕ Yangi kanal qo'shish", callback_data="ch_add")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def my_channels_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Yangi kanal qo'shish", callback_data="btn_add_channel")]
    ])


__all__ = ["channels_selection_keyboard", "my_channels_keyboard"]
