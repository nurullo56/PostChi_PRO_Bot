from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def ai_quiz_topics_keyboard() -> InlineKeyboardMarkup:
    """Mavzu tanlash yoki tezkor generatsiya klaviaturasi."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🎲 Avto (Kanal mavzusida)", callback_data="ai_topic:avto"),
        ],
        [
            InlineKeyboardButton(
                text="💡 Mantiqiy savol", callback_data="ai_topic:mantiq"),
            InlineKeyboardButton(
                text="🧠 Qiziqarli fakt", callback_data="ai_topic:fakt"),
        ],
        [
            InlineKeyboardButton(
                text="📚 Tarix va Madaniyat", callback_data="ai_topic:tarix"),
            InlineKeyboardButton(
                text="💻 IT va Texnologiya", callback_data="ai_topic:it"),
        ],
        [
            InlineKeyboardButton(
                text="❌ Bekor qilish", callback_data="ai_cancel"),
        ],
    ])


def build_ai_options_keyboard(
    options: list[dict], is_preview: bool = False
) -> InlineKeyboardMarkup:
    """Variant tugmalarini generatsiya qilish."""
    rows: list[list[InlineKeyboardButton]] = []
    current_row: list[InlineKeyboardButton] = []
    all_short = all(len(opt.get("text", "")) <= 14 for opt in options)

    for idx, opt in enumerate(options):
        cb = f"ai_prev:{idx}" if is_preview else f"ib:{opt.get('id', idx)}"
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


def ai_quiz_confirm_keyboard(preview_kb: InlineKeyboardMarkup) -> InlineKeyboardMarkup:
    """Tasdiqlash, qayta generatsiya va bekor qilish klaviaturasi."""
    return InlineKeyboardMarkup(inline_keyboard=[
        *preview_kb.inline_keyboard,
        [
            InlineKeyboardButton(
                text="🚀 Kanalga chiqarish", callback_data="ai_publish"),
        ],
        [
            InlineKeyboardButton(
                text="🔄 Boshqa savol", callback_data="ai_regenerate"),
            InlineKeyboardButton(
                text="❌ Bekor qilish", callback_data="ai_cancel"),
        ],
    ])


__all__ = [
    "ai_quiz_topics_keyboard",
    "build_ai_options_keyboard",
    "ai_quiz_confirm_keyboard",
]
