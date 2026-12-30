import html
import secrets

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from app.bot.handlers.user.channels import resolve_channel
from app.bot.keyboards.user.channels_kb import channels_selection_keyboard
from app.bot.keyboards.user.posts_kb import (
    build_options_keyboard, confirm_publish_keyboard, finish_options_keyboard,
)
from app.bot.states.user.posts_state import NewPost
from app.core.config import Settings
from app.repositories.links_repo import LinkRepository
from app.repositories.posts_repo import PostRepository
from app.services.subscription_service import is_member

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)


async def notify_result(query: CallbackQuery, text: str) -> None:
    try:
        await query.message.edit_reply_markup(reply_markup=None)
    except TelegramAPIError:
        pass
    if query.message.text:
        try:
            await query.message.edit_text(text, parse_mode="HTML")
            return
        except TelegramAPIError:
            pass
    await query.message.answer(text, parse_mode="HTML")


@router.message(CommandStart(deep_link=True))
async def open_answer(
    message: Message, command: CommandObject, bot: Bot, posts: PostRepository
) -> None:
    raw = (command.args or "").removeprefix("a_")
    post = await posts.get(int(raw)) if raw.isdecimal() else None
    if not post:
        await message.answer("Post topilmadi.")
    elif await is_member(bot, post["chat_id"], message.from_user.id):
        await posts.click(int(raw), message.from_user.id, True)
        await message.answer(post["answer"], parse_mode=None)
    else:
        await message.answer("Avval kanalga obuna bo'ling.")


@router.message(Command("newpost"))
@router.callback_query(F.data == "btn_newpost")
async def new_post(
    event: Message | CallbackQuery, state: FSMContext, posts: PostRepository
) -> None:
    user_id = event.from_user.id
    user_channels = await posts.get_user_channels(user_id)
    await state.set_state(NewPost.channel)

    if user_channels:
        markup = channels_selection_keyboard(user_channels)
        text = (
            "<b>Qaysi kanalga post yaratmoqchisiz?</b>\n\n"
            "Quyidagi saqlangan kanallaringizdan birini tanlang yoki yangi kanal qo'shing:"
        )
    else:
        markup = None
        text = (
            "<b>Kanalni ulang:</b>\n\n"
            "1. Botni kanalingizga <b>admin</b> qiling.\n"
            "2. So'ng kanal <b>@username</b>ini, <b>-100... ID</b>sini yuboring yoki <b>kanaldan biror xabarni shu yerga uzating (forward qiling)</b>."
        )

    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=markup, parse_mode="HTML")
        await event.answer()
    else:
        await event.answer(text, reply_markup=markup, parse_mode="HTML")


@router.callback_query(NewPost.channel, F.data.startswith("ch_sel:"))
async def select_existing_channel(
    query: CallbackQuery, state: FSMContext, posts: PostRepository
) -> None:
    ch_id = int(query.data.split(":")[1])
    channel = await posts.get_channel_by_id(ch_id)
    if not channel:
        await query.answer("Kanal topilmadi.", show_alert=True)
        return
    await state.update_data(
        chat_id=channel["chat_id"], ref=channel["chat_ref"], title=channel["title"])
    await state.set_state(NewPost.question)
    await query.message.edit_text(
        f"✅ Tanlangan kanal: <b>{html.escape(channel['title'])}</b> ({channel['chat_ref']})\n\n"
        f"Endi <b>savolni</b> (matn, rasm yoki video) yuboring:",
        parse_mode="HTML")
    await query.answer()


@router.callback_query(NewPost.channel, F.data == "ch_add")
async def ask_new_channel(query: CallbackQuery, state: FSMContext) -> None:
    await query.message.edit_text(
        "<b>Yangi kanal qo'shish:</b>\n\n"
        "1. Botni kanalingizga <b>admin</b> qiling.\n"
        "2. So'ng kanal <b>@username</b>ini, <b>-100... ID</b>sini yuboring yoki <b>kanaldan biror xabarni shu yerga uzating (forward qiling)</b>.",
        parse_mode="HTML")
    await query.answer()


@router.message(NewPost.channel)
async def set_channel(
    message: Message, state: FSMContext, bot: Bot, posts: PostRepository
) -> None:
    resolved = await resolve_channel(bot, message)
    if not resolved:
        await message.answer(
            "❌ Kanal topilmadi yoki siz va bot kanalda admin emassiz.\n\n"
            "Iltimos, botni kanalga admin qilib, so'ng @username yoki ID yuboring, yoki kanaldan biror xabarni shu yerga uzating (forward qiling).")
        return
    chat_id, ref, title = resolved
    await posts.add_channel(message.from_user.id, chat_id, ref, title)
    await state.update_data(chat_id=chat_id, ref=ref, title=title)
    await state.set_state(NewPost.question)
    await message.answer(
        f"✅ Kanal muvaffaqiyatli saqlandi: <b>{html.escape(title)}</b> ({ref})\n\n"
        f"Endi <b>savolni</b> (matn, rasm yoki video) yuboring:",
        parse_mode="HTML")


@router.message(NewPost.question)
async def set_question(message: Message, state: FSMContext) -> None:
    if message.media_group_id:
        await message.answer("Albom qo'llanmaydi, bitta xabar yuboring.")
        return
    if message.text:
        await state.update_data(
            question=message.text, is_media=False, options=[])
    elif message.caption or message.photo or message.video:
        await state.update_data(
            question=message.caption or "",
            is_media=True,
            source_id=message.message_id,
            options=[])
    else:
        await message.answer("Iltimos, savol matnini (yoki rasm/video) yuboring.")
        return

    await state.set_state(NewPost.option_text)
    await message.answer(
        "<b>1-variant (tugma matni)ni</b> yuboring:\n"
        "(Masalan: <code>2 ta</code>, <code>5 ta</code> yoki <code>Javobi ✅</code>)",
        parse_mode="HTML")


@router.message(NewPost.option_text, F.text)
async def set_option_text(message: Message, state: FSMContext) -> None:
    text = message.text.strip()
    if len(text) > 64:
        await message.answer("Variant matni 64 belgidan oshmasligi kerak.")
        return
    await state.update_data(current_option_text=text)
    await state.set_state(NewPost.option_alert)
    await message.answer(
        f"«<b>{html.escape(text)}</b>» varianti bosilganda <b>kanalga obuna bo'lganlarga</b> chiqadigan javob matnini yuboring:\n"
        f"(Masalan: <code>To'g'ri javob ✅</code> yoki <code>Afsuski noto'g'ri ❌</code>)\n\n"
        f"<i>Eslatma: Telegram alert oynasi 200 belgiga qadar matnni ko'rsatadi.</i>",
        parse_mode="HTML")


@router.message(NewPost.option_alert, F.text)
async def set_option_alert(message: Message, state: FSMContext) -> None:
    alert = message.text.strip()
    if len(alert) > 200:
        await message.answer(
            f"Javob matni 200 belgidan oshmasligi kerak (hozir {len(alert)} belgi). Qisqartirib qayta yuboring.")
        return
    data = await state.get_data()
    options = list(data.get("options", []))
    options.append({
        "text": data["current_option_text"],
        "alert": alert,
    })
    await state.update_data(options=options)
    await state.set_state(NewPost.option_text)

    finish_kb = finish_options_keyboard()
    opt_list = "\n".join(
        f"{i+1}. <b>{html.escape(o['text'])}</b> ➔ {html.escape(o['alert'])}"
        for i, o in enumerate(options)
    )

    await message.answer(
        f"✅ <b>{len(options)}-variant qo'shildi!</b>\n\n"
        f"<b>Hozirgi variantlar ro'yxati:</b>\n{opt_list}\n\n"
        f"Yana variant qo'shmoqchi bo'lsangiz, <b>navbatdagi variant matnini</b> yuboring.\n"
        f"Agar barcha variantlar kiritib bo'lingan bo'lsa, pastdagi <b>«Tayyor ✅»</b> tugmasini bosing.",
        reply_markup=finish_kb,
        parse_mode="HTML")


@router.callback_query(NewPost.option_text, F.data == "np_finish")
async def finish_options(query: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    options = data.get("options", [])
    if not options:
        await query.answer("Kamida 1 ta variant qo'shishingiz kerak!", show_alert=True)
        return
    await state.set_state(NewPost.confirm)
    preview_kb = build_options_keyboard(options, is_preview=True)
    confirm_kb = confirm_publish_keyboard(preview_kb)

    if data.get("is_media"):
        await query.message.answer(
            f"📢 <b>Kanal:</b> {html.escape(data['title'])} ({data['ref']})\n\n"
            f"<b>Post ko'rinishi (Preview):</b>\n"
            f"<i>Variantlarni bosib, ularning javobini sinab ko'rishingiz mumkin:</i>",
            parse_mode="HTML")
        await bot.copy_message(
            query.message.chat.id, query.message.chat.id, data["source_id"],
            reply_markup=confirm_kb)
    else:
        q_text = html.escape(data.get("question", ""))
        await query.message.answer(
            f"📢 <b>Kanal:</b> {html.escape(data['title'])} ({data['ref']})\n\n"
            f"<b>Post ko'rinishi (Preview):</b>\n"
            f"────────────────────\n"
            f"{q_text}\n"
            f"────────────────────\n\n"
            f"<i>Variantlarni bosib, ularning javobini sinab ko'rishingiz mumkin:</i>",
            reply_markup=confirm_kb,
            parse_mode="HTML")
    await query.answer()


@router.callback_query(NewPost.confirm, F.data.startswith("np_prev:"))
async def preview_option_click(query: CallbackQuery, state: FSMContext) -> None:
    idx = int(query.data.split(":")[1])
    data = await state.get_data()
    options = data.get("options", [])
    if 0 <= idx < len(options):
        await query.answer(f"Javob: {options[idx]['alert']}", show_alert=True)
    else:
        await query.answer()


@router.callback_query(NewPost.confirm, F.data == "np_cancel")
async def cancel_publish(query: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await notify_result(query, "Post bekor qilindi ❌")
    await query.answer()


@router.callback_query(NewPost.confirm, F.data == "np_publish")
async def confirm_publish(
    query: CallbackQuery, state: FSMContext, bot: Bot,
    posts: PostRepository, links: LinkRepository, settings: Settings,
) -> None:
    data = await state.get_data()
    user_id = query.from_user.id
    plan = await posts.reserve(user_id, settings.free_posts)
    if not plan:
        await query.answer("Bepul limit tugadi. /buy orqali davom eting.", show_alert=True)
        await notify_result(
            query, "Limit tugaganligi sababli post joylanmadi. /buy orqali tarif oling.")
        await state.clear()
        return

    chat_id = data["chat_id"]
    options = data.get("options", [])
    saved_options = []
    for opt in options:
        btn_id = await links.add_button(chat_id, opt["text"], opt["alert"])
        saved_options.append({"text": opt["text"], "id": btn_id})

    real_kb = build_options_keyboard(saved_options, is_preview=False)

    try:
        if data.get("is_media"):
            sent = await bot.copy_message(
                chat_id, query.message.chat.id, data["source_id"],
                reply_markup=real_kb)
        else:
            sent = await bot.send_message(
                chat_id, data["question"],
                reply_markup=real_kb, parse_mode=None)
    except TelegramAPIError as err:
        if plan == "free":
            await posts.refund(user_id)
        await notify_result(
            query, f"Kanalga yuborilmadi: {err}. Bot huquqlarini tekshiring.")
        await query.answer("Xatolik yuz berdi!", show_alert=True)
        await state.clear()
        return

    await state.clear()

    if data.get("ref", "").startswith("@"):
        post_link = f"https://t.me/{data['ref'].lstrip('@')}/{sent.message_id}"
    else:
        clean_id = str(chat_id).removeprefix("-100")
        post_link = f"https://t.me/c/{clean_id}/{sent.message_id}"

    import json
    ref_code = f"{sent.message_id}{secrets.token_hex(4)}"
    question_text = data.get("question") or "Yangi interaktiv post!"
    ref_buttons_data = [{"text": opt["text"], "url": post_link} for opt in options]
    buttons_json = json.dumps(ref_buttons_data)
    await posts.save_referral_post(ref_code, question_text, buttons_json)

    bot_info = await bot.me()
    inline_share_code = f"@{bot_info.username} {ref_code}"

    await notify_result(
        query,
        f"✅ <b>Post kanalga muvaffaqiyatli joylandi!</b>\n\n"
        f"🔗 <b>Post havolasi:</b> {post_link}\n\n"
        f"📢 <b>Boshqa kanallarga tarqatish uchun yo'naltiruvchi post quyida berildi 👇</b>\n"
        f"<i>(Odamlar variantlardan birini bossa, to'g'ridan-to'g'ri kanalingizdagi postga o'tib boradi)</i>\n\n"
        f"📋 <b>Ulashish kodi:</b> <code>{inline_share_code}</code>\n"
        f"<i>(Ushbu kodni bosib nusxalang va istalgan guruh yoki kanalga yuborsangiz, xuddi shu post barcha tugmalari bilan chiqadi!)</i>")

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

    if data.get("is_media"):
        await bot.copy_message(
            query.message.chat.id, query.message.chat.id, data["source_id"],
            reply_markup=redirect_kb)
    else:
        await bot.send_message(
            query.message.chat.id, question_text,
            reply_markup=redirect_kb, parse_mode=None)

    await query.answer("Joylandi!")


@router.callback_query(F.data.startswith("a:"))
async def show_answer(
    query: CallbackQuery, bot: Bot, posts: PostRepository
) -> None:
    post_id = int(query.data[2:])
    post = await posts.get(post_id)
    if not post:
        await query.answer("Post topilmadi.", show_alert=True)
        return
    member = await is_member(bot, post["chat_id"], query.from_user.id)
    short = len(post["answer"]) <= 200
    await posts.click(post_id, query.from_user.id, member and short)
    if not member:
        await query.answer("Avval kanalga obuna bo'ling!", show_alert=True)
    elif short:
        await query.answer(post["answer"], show_alert=True)
    else:
        me = await bot.me()
        await query.answer(url=f"https://t.me/{me.username}?start=a_{post_id}")
