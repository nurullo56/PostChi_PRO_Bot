from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def channel_consult_topics_keyboard() -> InlineKeyboardMarkup:
    """Yangi kanal ochish uchun qiziqish / soha tanlash klaviaturasi."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="💼 Biznes va Savdo", callback_data="cs_cat:biznes"),
            InlineKeyboardButton(
                text="💻 IT va Dasturlash", callback_data="cs_cat:it"),
        ],
        [
            InlineKeyboardButton(
                text="🧠 Psixologiya va Rivojlanish", callback_data="cs_cat:psixologiya"),
            InlineKeyboardButton(
                text="📚 Ta'lim va Tillar", callback_data="cs_cat:talim"),
        ],
        [
            InlineKeyboardButton(
                text="🎬 Kino va Ko'ngilochar", callback_data="cs_cat:media"),
            InlineKeyboardButton(
                text="🌟 Faktlar va Dunyoqarash", callback_data="cs_cat:faktlar"),
        ],
        [
            InlineKeyboardButton(
                text="❌ Bekor qilish", callback_data="cs_cancel"),
        ],
    ])


def channel_consult_actions_keyboard() -> InlineKeyboardMarkup:
    """Natija chiqqandan keyingi boshqaruv tugmalari."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🔄 Boshqa g'oyalar generatsiya qilish", callback_data="cs_regen"),
        ],
        [
            InlineKeyboardButton(
                text="💡 Boshqa soha tanlash", callback_data="cs_new_topic"),
            InlineKeyboardButton(
                text="🔙 Bosh menyu", callback_data="cs_cancel"),
        ],
    ])


__all__ = [
    "channel_consult_topics_keyboard",
    "channel_consult_actions_keyboard",
]
