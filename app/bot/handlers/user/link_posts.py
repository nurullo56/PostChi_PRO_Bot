import html
import json
import secrets

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.bot.keyboards.user.links_kb import (
    build_link_keyboard, finish_link_keyboard, quick_link_keyboard,
)
from app.bot.states.user.links_state import LinkPost
from app.repositories.links_repo import LinkRepository
from app.repositories.referrals_repo import ReferralRepository
from app.services.subscription_service import is_member

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)

NOT_COMMAND = ~F.text.startswith("/")
DEFAULT_UNSUBSCRIBED_ALERT = "Javobni bilish uchun avval kanalga obuna bo'ling 😇"


@router.message(Command("linkpost"))
@router.callback_query(F.data == "btn_linkpost")
async def begin_link_post(event: Message | CallbackQuery, state: FSMContext) -> None:
    await state.set_state(LinkPost.content)
    text = (
        "🔗 <b>Yo'naltiruvchi post yaratish:</b>\n\n"
        "Boshqa kanallarga tarqatiladigan reklama postini yuboring (matn, rasm yoki video):"
    )
    if isinstance(event, CallbackQuery):
        await event.message.answer(text, parse_mode="HTML")
        await event.answer()
    else:
        await event.answer(text, parse_mode="HTML")


@router.message(LinkPost.content, NOT_COMMAND)
async def set_link_content(message: Message, state: FSMContext) -> None:
    if message.media_group_id:
        await message.answer("Albom qo'llanmaydi, bitta xabar yuboring.")
        return
    text = message.text or message.caption or ""
    await state.update_data(
        source_id=message.message_id,
        is_media=bool(message.photo or message.video),
        text=text,
        buttons=[],
        last_url=None,
        auto_url=None)
    await state.set_state(LinkPost.button_text)
    await message.answer(
        "<b>1-tugma matnini</b> yuboring:\n"
        "(Masalan: <code>JAVOBI ✅</code>, <code>1-qism 🎬</code> yoki <code>2 ta</code>)",
        parse_mode="HTML")


@router.message(LinkPost.button_text, F.text, NOT_COMMAND)
async def set_link_button(message: Message, state: FSMContext) -> None:
    btn_text = message.text.strip()
    if len(btn_text) > 64:
        await message.answer("Tugma matni 64 belgidan oshmasligi kerak.")
        return

    data = await state.get_data()
    auto_url = data.get("auto_url")

    if auto_url:
        buttons = list(data.get("buttons", []))
        buttons.append({"text": btn_text, "url": auto_url})
        await state.update_data(buttons=buttons)

        finish_kb = finish_link_keyboard()
        btn_list = "\n".join(
            f"{i+1}. <b>{html.escape(b['text'])}</b> ➔ {html.escape(b['url'])}"
            for i, b in enumerate(buttons)
        )
        await message.answer(
            f"✅ <b>{len(buttons)}-tugma qo'shildi!</b> <i>(Havola avtomatik biriktirildi)</i>\n\n"
            f"<b>Hozirgi tugmalar ro'yxati:</b>\n{btn_list}\n\n"
            f"Yana tugma qo'shmoqchi bo'lsangiz, <b>navbatdagi tugma matnini</b> yuboring.\n"
            f"Agar barcha tugmalar kiritib bo'lingan bo'lsa, pastdagi <b>«Tayyor ✅»</b> tugmasini bosing.",
            reply_markup=finish_kb,
            parse_mode="HTML")
        return

    await state.update_data(current_btn_text=btn_text)
    await state.set_state(LinkPost.button_url)

    last_url = data.get("last_url")
    if last_url:
        quick_kb = quick_link_keyboard(last_url)
        await message.answer(
            f"«<b>{html.escape(btn_text)}</b>» tugmasi bosilganda olib boruvchi havolani yuboring\n"
            f"yoki oldingi havolani ishlatish uchun pastdagi tugmani bosing 👇",
            reply_markup=quick_kb,
            parse_mode="HTML")
    else:
        await message.answer(
            f"«<b>{html.escape(btn_text)}</b>» tugmasi bosilganda olib boruvchi havolani (link) yuboring:\n"
            f"(Masalan: <code>https://t.me/kanal/78</code>)",
            parse_mode="HTML")


@router.callback_query(LinkPost.button_url, F.data.in_({"lp_use_last", "lp_use_auto"}))
async def apply_last_url(query: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    last_url = data.get("last_url")
    if not last_url:
        await query.answer("Avvalgi havola topilmadi.", show_alert=True)
        return

    btn_text = data.get("current_btn_text", "Tugma")
    buttons = list(data.get("buttons", []))
    buttons.append({"text": btn_text, "url": last_url})

    update_payload = {"buttons": buttons}
    if query.data == "lp_use_auto":
        update_payload["auto_url"] = last_url

    await state.update_data(**update_payload)
    await state.set_state(LinkPost.button_text)

    finish_kb = finish_link_keyboard()
    btn_list = "\n".join(
        f"{i+1}. <b>{html.escape(b['text'])}</b> ➔ {html.escape(b['url'])}"
        for i, b in enumerate(buttons)
    )
    auto_note = (
        "\n⚡ <i>Keyingi barcha tugmalarga ham ushbu link avtomatik biriktiriladi.</i>"
        if query.data == "lp_use_auto" else ""
    )

    await query.message.edit_text(
        f"✅ <b>{len(buttons)}-tugma qo'shildi!</b>{auto_note}\n\n"
        f"<b>Hozirgi tugmalar ro'yxati:</b>\n{btn_list}\n\n"
        f"Yana tugma qo'shmoqchi bo'lsangiz, <b>navbatdagi tugma matnini</b> yuboring.\n"
        f"Agar barcha tugmalar kiritib bo'lingan bo'lsa, pastdagi <b>«Tayyor ✅»</b> tugmasini bosing.",
        reply_markup=finish_kb,
        parse_mode="HTML")
    await query.answer()


@router.message(LinkPost.button_url, F.text, NOT_COMMAND)
async def set_link_url(message: Message, state: FSMContext) -> None:
    url = message.text.strip()
    if not url.startswith("http://") and not url.startswith("https://"):
        await message.answer("Havola http:// yoki https:// bilan boshlanishi kerak.")
        return

    data = await state.get_data()
    buttons = list(data.get("buttons", []))
    buttons.append({
        "text": data["current_btn_text"],
        "url": url,
    })
    await state.update_data(buttons=buttons, last_url=url)
    await state.set_state(LinkPost.button_text)

    finish_kb = finish_link_keyboard()
    btn_list = "\n".join(
        f"{i+1}. <b>{html.escape(b['text'])}</b> ➔ {html.escape(b['url'])}"
        for i, b in enumerate(buttons)
    )

    await message.answer(
        f"✅ <b>{len(buttons)}-tugma qo'shildi!</b>\n\n"
        f"<b>Hozirgi tugmalar ro'yxati:</b>\n{btn_list}\n\n"
        f"Yana tugma qo'shmoqchi bo'lsangiz, <b>navbatdagi tugma matnini</b> yuboring.\n"
        f"Agar barcha tugmalar kiritib bo'lingan bo'lsa, pastdagi <b>«Tayyor ✅»</b> tugmasini bosing.",
        reply_markup=finish_kb,
        parse_mode="HTML")


@router.callback_query(LinkPost.button_text, F.data == "lp_finish")
async def finish_link_post(
    query: CallbackQuery, state: FSMContext, bot: Bot, referrals: ReferralRepository
) -> None:
    data = await state.get_data()
    buttons = data.get("buttons", [])
    if not buttons:
        await query.answer("Kamida 1 ta tugma qo'shishingiz kerak!", show_alert=True)
        return

    await state.clear()
    ref_code = secrets.token_hex(6)
    post_text = data.get("text") or "Yangi interaktiv post!"
    buttons_json = json.dumps(buttons)
    await referrals.save_referral_post(ref_code, post_text, buttons_json)

    me = await bot.me()
    keyboard = build_link_keyboard(buttons, ref_code=ref_code)

    await query.message.answer(
        f"✅ <b>Yo'naltiruvchi post tayyorlandi!</b> (Jami {len(buttons)} ta tugma)\n\n"
        f"🔑 <b>Inline kod:</b> <code>@{me.username} {ref_code}</code>\n\n"
        f"<b>Qanday tarqatasiz:</b>\n"
        f"1. Quyidagi tayyor postni boshqa kanallarga <b>Forward (uzatish)</b> qiling;\n"
        f"2. Yoki pastdagi <b>«🚀 Boshqa kanal/guruhga ulashish»</b> tugmasini bosib, istalgan chatga inline yuboring 👇",
        parse_mode="HTML")

    if data.get("is_media"):
        await bot.copy_message(
            query.message.chat.id, query.message.chat.id, data["source_id"],
            reply_markup=keyboard)
    else:
        await bot.send_message(
            query.message.chat.id, post_text,
            reply_markup=keyboard, parse_mode=None)

    await query.answer()


@router.callback_query(F.data.startswith("ib:"))
async def handle_interactive_click(
    query: CallbackQuery, bot: Bot, links: LinkRepository
) -> None:
    button_id = int(query.data[3:])
    button = await links.get_button(button_id)

    if not button:
        await query.answer("Ushbu tugma ma'lumotlari topilmadi.", show_alert=True)
        return

    chat_id = button["chat_id"]
    member = await is_member(bot, chat_id, query.from_user.id)

    if not member:
        await query.answer(DEFAULT_UNSUBSCRIBED_ALERT, show_alert=True)
    else:
        await query.answer(button["alert_text"], show_alert=True)
