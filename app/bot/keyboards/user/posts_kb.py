from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def build_options_keyboard(
    options: list[dict], is_preview: bool = False
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    current_row: list[InlineKeyboardButton] = []
    all_short = all(len(opt.get("text", "")) <= 14 for opt in options)

    for idx, opt in enumerate(options):
        cb = f"np_prev:{idx}" if is_preview else f"ib:{opt.get('id', idx)}"
        btn = InlineKeyboardButton(text=opt["text"], callback_data=cb)
        if all_short:
            current_row.append(btn)
            if len(current_row) == 2:
                rows.append(current_row)
                current_row = []
        else:
            rows.append([btn])

    if current_row:
        rows.append(current_row)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def finish_options_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="✅ Tayyor (Postni ko'rish)", callback_data="np_finish")
    ]])


def confirm_publish_keyboard(preview_kb: InlineKeyboardMarkup) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        *preview_kb.inline_keyboard,
        [
            InlineKeyboardButton(
                text="✅ Kanalga joylash", callback_data="np_publish"),
            InlineKeyboardButton(
                text="❌ Bekor qilish", callback_data="np_cancel"),
        ],
    ])


__all__ = [
    "build_options_keyboard",
    "finish_options_keyboard",
    "confirm_publish_keyboard",
]
