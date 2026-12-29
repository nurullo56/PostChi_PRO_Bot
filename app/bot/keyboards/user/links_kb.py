from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def build_link_keyboard(
    buttons: list[dict], ref_code: str | None = None
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    current_row: list[InlineKeyboardButton] = []
    all_short = all(len(b.get("text", "")) <= 14 for b in buttons)

    for b in buttons:
        btn = InlineKeyboardButton(text=b["text"], url=b["url"])
        if all_short:
            current_row.append(btn)
            if len(current_row) == 2:
                rows.append(current_row)
                current_row = []
        else:
            rows.append([btn])

    if current_row:
        rows.append(current_row)

    if ref_code:
        rows.append([
            InlineKeyboardButton(
                text="🚀 Boshqa kanal/guruhga ulashish",
                switch_inline_query=ref_code)
        ])

    return InlineKeyboardMarkup(inline_keyboard=rows)


def finish_link_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text="✅ Tayyor (Postni ko'rish)", callback_data="lp_finish")
    ]])


def quick_link_keyboard(last_url: str) -> InlineKeyboardMarkup:
    short_url = last_url if len(last_url) <= 35 else f"{last_url[:32]}..."
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text=f"🔗 Shu linkni ishlatish ({short_url})",
            callback_data="lp_use_last")],
        [InlineKeyboardButton(
            text="⚡ Barcha keyingi tugmalarga ham shu link",
            callback_data="lp_use_auto")],
    ])


__all__ = [
    "build_link_keyboard",
    "finish_link_keyboard",
    "quick_link_keyboard",
]
