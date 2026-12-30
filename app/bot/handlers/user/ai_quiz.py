import html
import json
import secrets

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from app.bot.handlers.user.channels import resolve_channel
from app.bot.keyboards.user.ai_quiz_kb import (
    ai_quiz_confirm_keyboard,
    ai_quiz_topics_keyboard,
    build_ai_options_keyboard,
)
from app.bot.keyboards.user.channels_kb import channels_selection_keyboard
from app.bot.states.user.ai_quiz_state import AIQuizState
from app.core.config import Settings
from app.repositories.links_repo import LinkRepository
from app.repositories.posts_repo import PostRepository
from app.services.ai_service import generate_channel_quiz
from app.services.streaming_service import show_thinking_draft

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)


async def _generate_and_show_preview(
    target_message: Message,
    state: FSMContext,
    settings: Settings,
    channel_title: str,
    topic: str,
) -> None:
    """Gemini orqali savol yaratadi va admin uchun Preview ko'rinishida yuboradi."""
    draft_id = secrets.randbelow(1_000_000) + 1
    try:
        await target_message.bot.send_chat_action(target_message.chat.id, "typing")
    except Exception:
        pass
    await show_thinking_draft(target_message.bot, target_message.chat.id, draft_id=draft_id)

    result = await generate_channel_quiz(
        api_key=settings.gemini_api_key,
        channel_title=channel_title,
        topic=topic,
    )

    if not result.get("success"):
        error_msg = result.get("error", "Noma'lum xatolik yuz berdi.")
        retry_kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="🔄 Qayta urinish", callback_data="ai_regenerate"),
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data="ai_cancel"),
        ]])
        await target_message.answer(error_msg, reply_markup=retry_kb, parse_mode="HTML")
        return

    question = result["question"]
    options = result["options"]

    await state.update_data(
        question=question,
        options=options,
        topic=topic,
    )
    await state.set_state(AIQuizState.confirm)

    preview_kb = build_ai_options_keyboard(options, is_preview=True)
    confirm_kb = ai_quiz_confirm_keyboard(preview_kb)

    q_escaped = html.escape(question)
    preview_text = (
        f"🤖 <b>Gemini AI viktorinani tayyorladi!</b>\n\n"
        f"📢 <b>Kanal:</b> {html.escape(channel_title)}\n"
        f"🎯 <b>Mavzu:</b> {html.escape(topic)}\n\n"
        f"<b>Post ko'rinishi (Preview):</b>\n"
        f"────────────────────\n"
        f"{q_escaped}\n"
        f"────────────────────\n\n"
        f"<i>Variantlarni bosib, javob alertlarini sinab ko'rishingiz mumkin:</i>"
    )

    await target_message.answer(preview_text, reply_markup=confirm_kb, parse_mode="HTML")


@router.message(Command("aiquiz"))
@router.callback_query(F.data == "btn_aiquiz")
async def start_ai_quiz(
    event: Message | CallbackQuery, state: FSMContext, posts: PostRepository
) -> None:
    user_id = event.from_user.id
    user_channels = await posts.get_user_channels(user_id)
    await state.set_state(AIQuizState.channel)

    if user_channels:
        markup = channels_selection_keyboard(user_channels)
        text = (
            "🤖 <b>Gemini AI Viktorina Yaratuvchi</b>\n\n"
            "Qaysi kanalingiz uchun qiziqarli viktorina yaratmoqchisiz?\n"
            "Quyidagi saqlangan kanallaringizdan birini tanlang:"
        )
    else:
        markup = None
        text = (
            "🤖 <b>Gemini AI Viktorina Yaratuvchi</b>\n\n"
            "Avval kanalni ulang:\n"
            "1. Botni kanalingizga <b>admin</b> qiling.\n"
            "2. So'ng kanal <b>@username</b>ini, <b>-100... ID</b>sini yuboring yoki "
            "<b>kanaldan biror xabarni shu yerga uzating (forward qiling)</b>."
        )

    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=markup, parse_mode="HTML")
        await event.answer()
    else:
        await event.answer(text, reply_markup=markup, parse_mode="HTML")


@router.callback_query(AIQuizState.channel, F.data.startswith("ch_sel:"))
async def ai_select_channel(
    query: CallbackQuery, state: FSMContext, posts: PostRepository
) -> None:
    ch_id = int(query.data.split(":")[1])
    channel = await posts.get_channel_by_id(ch_id)
    if not channel:
        await query.answer("Kanal topilmadi.", show_alert=True)
        return

    await state.update_data(
        chat_id=channel["chat_id"],
        ref=channel["chat_ref"],
        title=channel["title"],
    )
    await state.set_state(AIQuizState.topic)

    text = (
        f"✅ Tanlangan kanal: <b>{html.escape(channel['title'])}</b> ({channel['chat_ref']})\n\n"
        "Viktorina qaysi mavzuda bo'lsin?\n\n"
        "Quyidagi tezkor mavzulardan birini tanlang yoki o'zingiz istagan mavzuni "
        "(masalan: <i>'O'zbekiston tarixi', 'Mantiqiy savol', 'Dasturlash'</i>) yozib yuboring:"
    )
    await query.message.edit_text(text, reply_markup=ai_quiz_topics_keyboard(), parse_mode="HTML")
    await query.answer()


@router.message(AIQuizState.channel)
async def ai_input_channel(
    message: Message, state: FSMContext, bot: Bot, posts: PostRepository
) -> None:
    resolved = await resolve_channel(bot, message)
    if not resolved:
        await message.answer(
            "❌ Kanal topilmadi yoki siz va bot kanalda admin emassiz.\n\n"
            "Iltimos, botni kanalga admin qilib, so'ng @username yoki ID yuboring."
        )
        return
    chat_id, ref, title = resolved
    await posts.add_channel(message.from_user.id, chat_id, ref, title)
    await state.update_data(chat_id=chat_id, ref=ref, title=title)
    await state.set_state(AIQuizState.topic)

    text = (
        f"✅ Kanal saqlandi: <b>{html.escape(title)}</b> ({ref})\n\n"
        "Viktorina qaysi mavzuda bo'lsin?\n\n"
        "Quyidagi tezkor mavzulardan birini tanlang yoki o'zingiz istagan mavzuni yozib yuboring:"
    )
    await message.answer(text, reply_markup=ai_quiz_topics_keyboard(), parse_mode="HTML")


@router.callback_query(AIQuizState.topic, F.data.startswith("ai_topic:"))
async def ai_topic_callback(
    query: CallbackQuery, state: FSMContext, settings: Settings
) -> None:
    topic_key = query.data.split(":")[1]
    topic_map = {
        "avto": "Kanal yo'nalishi va mavzusiga mos qiziqarli savol",
        "mantiq": "Mantiqiy va topqirlik savoli",
        "fakt": "Insonni hayratga soluvchi qiziqarli fakt",
        "tarix": "Tarix va madaniyatga oid qiziqarli savol",
        "it": "IT, sun'iy intellekt va zamonaviy texnologiyalar",
    }
    topic = topic_map.get(topic_key, "Kanal yo'nalishiga mos savol")
    data = await state.get_data()
    channel_title = data.get("title", "Kanal")

    await query.answer()
    await _generate_and_show_preview(query.message, state, settings, channel_title, topic)


@router.message(AIQuizState.topic, F.text)
async def ai_topic_text(
    message: Message, state: FSMContext, settings: Settings
) -> None:
    topic = message.text.strip()
    data = await state.get_data()
    channel_title = data.get("title", "Kanal")

    await _generate_and_show_preview(message, state, settings, channel_title, topic)


@router.callback_query(AIQuizState.confirm, F.data.startswith("ai_prev:"))
async def ai_preview_click(query: CallbackQuery, state: FSMContext) -> None:
    idx = int(query.data.split(":")[1])
    data = await state.get_data()
    options = data.get("options", [])
    if 0 <= idx < len(options):
        alert = options[idx].get("alert", "Javob")
        await query.answer(f"Javob: {alert}", show_alert=True)
    else:
        await query.answer()


@router.callback_query(F.data == "ai_regenerate")
async def ai_regenerate_click(
    query: CallbackQuery, state: FSMContext, settings: Settings
) -> None:
    data = await state.get_data()
    channel_title = data.get("title", "Kanal")
    topic = data.get("topic", "Kanal yo'nalishiga mos savol")

    await query.answer("Yangi savol tayyorlanmoqda...")
    await _generate_and_show_preview(query.message, state, settings, channel_title, topic)


@router.callback_query(F.data == "ai_cancel")
async def ai_cancel_click(query: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    try:
        await query.message.edit_reply_markup(reply_markup=None)
    except TelegramAPIError:
        pass
    await query.message.answer("Viktorina yaratish bekor qilindi ❌")
    await query.answer()


@router.callback_query(AIQuizState.confirm, F.data == "ai_publish")
async def ai_publish_click(
    query: CallbackQuery,
    state: FSMContext,
    bot: Bot,
    posts: PostRepository,
    links: LinkRepository,
    settings: Settings,
) -> None:
    data = await state.get_data()
    user_id = query.from_user.id

    plan = await posts.reserve(user_id, settings.free_posts)
    if not plan:
        await query.answer("Bepul limit tugadi. /buy orqali davom eting.", show_alert=True)
        await query.message.answer("Limit tugaganligi sababli post joylanmadi. /buy orqali tarif oling.")
        await state.clear()
        return

    chat_id = data["chat_id"]
    options = data.get("options", [])
    question_text = data.get("question", "")

    saved_options = []
    for opt in options:
        btn_id = await links.add_button(chat_id, opt["text"], opt["alert"])
        saved_options.append({"text": opt["text"], "id": btn_id})

    real_kb = build_ai_options_keyboard(saved_options, is_preview=False)

    try:
        sent = await bot.send_message(
            chat_id,
            question_text,
            reply_markup=real_kb,
            parse_mode=None,
        )
    except TelegramAPIError as err:
        if plan == "free":
            await posts.refund(user_id)
        await query.message.answer(f"❌ Kanalga yuborilmadi: {err}. Bot huquqlarini tekshiring.")
        await query.answer("Xatolik yuz berdi!", show_alert=True)
        await state.clear()
        return

    await state.clear()

    if data.get("ref", "").startswith("@"):
        post_link = f"https://t.me/{data['ref'].lstrip('@')}/{sent.message_id}"
    else:
        clean_id = str(chat_id).removeprefix("-100")
        post_link = f"https://t.me/c/{clean_id}/{sent.message_id}"

    ref_code = f"{sent.message_id}{secrets.token_hex(4)}"
    ref_buttons_data = [{"text": opt["text"], "url": post_link} for opt in options]
    buttons_json = json.dumps(ref_buttons_data)
    await posts.save_referral_post(ref_code, question_text, buttons_json)

    try:
        await query.message.edit_reply_markup(reply_markup=None)
    except TelegramAPIError:
        pass

    bot_info = await bot.me()
    inline_share_code = f"@{bot_info.username} {ref_code}"

    await query.message.answer(
        f"✅ <b>AI Viktorina kanalga muvaffaqiyatli joylandi!</b>\n\n"
        f"🔗 <b>Post havolasi:</b> {post_link}\n\n"
        f"📢 <b>Boshqa kanallarga tarqatish uchun yo'naltiruvchi post quyida berildi 👇</b>\n"
        f"<i>(Odamlar variantlardan birini bossa, to'g'ridan-to'g'ri kanalingizdagi postga o'tib boradi)</i>\n\n"
        f"📋 <b>Ulashish kodi:</b> <code>{inline_share_code}</code>\n"
        f"<i>(Ushbu kodni bosib nusxalang va istalgan guruh yoki kanalga yuborsangiz, xuddi shu post barcha tugmalari bilan chiqadi!)</i>",
        parse_mode="HTML",
    )

    redirect_rows: list[list[InlineKeyboardButton]] = []
    all_short = all(len(opt.get("text", "")) <= 14 for opt in options)
    curr_row: list[InlineKeyboardButton] = []
    for opt in options:
        btn = InlineKeyboardButton(text=opt["text"], url=post_link)
        if all_short:
            curr_row.append(btn)
            if len(curr_row) == 2:
                redirect_rows.append(curr_row)
                curr_row = []
        else:
            redirect_rows.append([btn])
    if curr_row:
        redirect_rows.append(curr_row)

    redirect_rows.append([
        InlineKeyboardButton(
            text="🚀 Boshqa kanal/guruhga ulashish",
            switch_inline_query=ref_code,
        )
    ])
    redirect_kb = InlineKeyboardMarkup(inline_keyboard=redirect_rows)

    await bot.send_message(
        query.message.chat.id,
        question_text,
        reply_markup=redirect_kb,
        parse_mode=None,
    )
    await query.answer("Joylandi!")


__all__ = ["router"]
