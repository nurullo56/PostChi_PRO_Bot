import html

from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.user.channel_consult_kb import (
    channel_consult_actions_keyboard,
    channel_consult_topics_keyboard,
)
from app.bot.states.user.channel_consult_state import ChannelConsultState
from app.core.config import Settings
from app.services.ai_service import consult_channel_ideas

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)


async def _generate_and_send_consultation(
    target_message: Message,
    state: FSMContext,
    settings: Settings,
    interest: str,
) -> None:
    """Gemini orqali kanal g'oyalarini oladi va chiroyli formatda foydalanuvchiga yuboradi."""
    loading_msg = await target_message.answer(
        "⏳ <b>Gemini AI siz uchun eng istiqbolli 3–4 ta kanal yo'nalishlari, logo g'oyalari va "
        "dastlabki postlar strategiyasini tayyorlamoqda...</b>\n"
        "<i>Iltimos, bir necha soniya kuting...</i>",
        parse_mode="HTML",
    )

    result = await consult_channel_ideas(
        api_key=settings.gemini_api_key,
        user_interest=interest,
    )

    try:
        await loading_msg.delete()
    except TelegramAPIError:
        pass

    if not result.get("success"):
        error_msg = result.get("error", "Xatolik yuz berdi.")
        await target_message.answer(error_msg, parse_mode="HTML")
        return

    ideas = result.get("ideas", [])
    if not ideas:
        await target_message.answer("Afsuski, g'oyalar topilmadi. Iltimos, boshqa sohani kiritib ko'ring.")
        return

    await state.update_data(current_interest=interest)

    lines = [
        "💡 <b>Gemini AI — Yangi Kanal G'oyalari va Maslahatlar</b>",
        f"🎯 <b>Soha / Qiziqish:</b> {html.escape(interest)}",
        "──────────────────────────────",
    ]

    for idx, idea in enumerate(ideas, start=1):
        title = html.escape(str(idea.get("title", f"{idx}-yo'nalish")))
        audience = html.escape(str(idea.get("audience", "-")))
        logo = html.escape(str(idea.get("logo_idea", "-")))
        bio = html.escape(str(idea.get("bio", "-")))

        names = idea.get("names", [])
        names_formatted = "\n".join(f"  • <code>{html.escape(str(n))}</code>" for n in names) or "  • Nom tavsiya etilmadi"

        posts = idea.get("post_ideas", [])
        posts_formatted = "\n".join(f"  {p_i+1}. {html.escape(str(p))}" for p_i, p in enumerate(posts)) or "  1. Kirish posti"

        block = (
            f"🌟 <b>{title}</b>\n\n"
            f"👥 <b>Maqsadli auditoriya:</b> {audience}\n\n"
            f"🏷 <b>Kanal nomi variantlari:</b>\n{names_formatted}\n\n"
            f"🎨 <b>Logo g'oyasi:</b> {logo}\n\n"
            f"📝 <b>Tavsiya etilgan Bio:</b>\n<i>«{bio}»</i>\n\n"
            f"🚀 <b>Dastlabki postlar g'oyasi:</b>\n{posts_formatted}\n"
            "──────────────────────────────"
        )
        lines.append(block)

    full_text = "\n\n".join(lines)

    actions_kb = channel_consult_actions_keyboard()

    if len(full_text) <= 4000:
        await target_message.answer(full_text, reply_markup=actions_kb, parse_mode="HTML")
    else:
        # Uzun bo'lsa xavfsiz bo'lib yuboramiz
        half = len(lines) // 2 + 1
        part1 = "\n\n".join(lines[:half])
        part2 = "\n\n".join(lines[half:])
        await target_message.answer(part1, parse_mode="HTML")
        await target_message.answer(part2, reply_markup=actions_kb, parse_mode="HTML")


@router.message(Command("consult"))
@router.callback_query(F.data == "btn_consult")
async def start_channel_consult(
    event: Message | CallbackQuery, state: FSMContext
) -> None:
    await state.set_state(ChannelConsultState.interest)
    text = (
        "💡 <b>Yangi Kanal Ochish Bo'yicha Gemini AI Maslahatchi</b>\n\n"
        "Yangi Telegram kanal ochmoqchisiz, lekin qaysi yo'nalish ommabop va daromadli "
        "bo'lishini yoki qanday nom qo'yishni bilmayapsizmi?\n\n"
        "O'zingiz qiziqqan soha, kasb yoki yo'nalishingizni <b>matn sifatida yozib yuboring</b> "
        "(masalan: <i>'Avtomobillar', 'Ingliz tili', 'Online savdo', 'Oshxona'</i>) "
        "yoki quyidagi ommabop sohalardan birini tanlang:"
    )

    kb = channel_consult_topics_keyboard()
    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=kb, parse_mode="HTML")
        await event.answer()
    else:
        await event.answer(text, reply_markup=kb, parse_mode="HTML")


@router.callback_query(ChannelConsultState.interest, F.data.startswith("cs_cat:"))
async def on_category_selected(
    query: CallbackQuery, state: FSMContext, settings: Settings
) -> None:
    cat_key = query.data.split(":")[1]
    category_map = {
        "biznes": "Biznes, savdo, startaplar va moliyaviy erkinlik",
        "it": "IT, dasturlash, sun'iy intellekt va texnologiyalar",
        "psixologiya": "Psixologiya, shaxsiy rivojlanish, motivatsiya va kitoblar",
        "talim": "Ta'lim, xorijiy tillar, xotirani kuchaytirish va grantlar",
        "media": "Kino, san'at, musika va madaniyat",
        "faktlar": "Hayratlanarli faktlar, geografiya va kashfiyotlar",
    }
    interest = category_map.get(cat_key, "Ommabop va daromadli Telegram kanal yo'nalishlari")
    await query.answer()
    await _generate_and_send_consultation(query.message, state, settings, interest)


@router.message(ChannelConsultState.interest, F.text)
async def on_custom_interest_text(
    message: Message, state: FSMContext, settings: Settings
) -> None:
    interest = message.text.strip()
    await _generate_and_send_consultation(message, state, settings, interest)


@router.callback_query(F.data == "cs_regen")
async def on_regenerate_consult(
    query: CallbackQuery, state: FSMContext, settings: Settings
) -> None:
    data = await state.get_data()
    interest = data.get("current_interest", "Ommabop Telegram kanallari")
    await query.answer("Yangi g'oyalar tayyorlanmoqda...")
    await _generate_and_send_consultation(query.message, state, settings, interest)


@router.callback_query(F.data == "cs_new_topic")
async def on_new_topic_consult(
    query: CallbackQuery, state: FSMContext
) -> None:
    await state.set_state(ChannelConsultState.interest)
    text = (
        "💡 <b>Yangi soha yoki qiziqishni kiriting:</b>\n\n"
        "O'zingiz istagan mavzuni yozing yoki quyidagilardan birini tanlang:"
    )
    await query.message.answer(text, reply_markup=channel_consult_topics_keyboard(), parse_mode="HTML")
    await query.answer()


@router.callback_query(F.data == "cs_cancel")
async def on_cancel_consult(
    query: CallbackQuery, state: FSMContext
) -> None:
    await state.clear()
    try:
        await query.message.edit_reply_markup(reply_markup=None)
    except TelegramAPIError:
        pass
    await query.message.answer("Maslahatchi bilan suhbat yakunlandi. Bosh menyudan xizmatingizni davom ettirishingiz mumkin! 🤝")
    await query.answer()


__all__ = ["router"]
