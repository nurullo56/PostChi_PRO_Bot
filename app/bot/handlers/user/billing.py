from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command
from aiogram.types import CallbackQuery, LabeledPrice, Message, PreCheckoutQuery

from app.bot.keyboards.user.common_kb import panel_keyboard
from app.core.config import Settings
from app.core.security import sign
from app.repositories.users_repo import UserRepository

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)


@router.message(Command("panel"))
@router.callback_query(F.data == "btn_panel")
async def panel_handler(event: Message | CallbackQuery, settings: Settings) -> None:
    user_id = event.from_user.id
    token = sign(settings.secret, "login", user_id, 600)
    login_url = f"{settings.web_url}/login?token={token}"
    text = (
        "📊 <b>Kanal statistikasi veb-paneli</b>\n\n"
        "Quyidagi tugma orqali panelni to'g'ridan-to'g'ri Telegram ichida (WebApp) ochishingiz mumkin 👇\n\n"
        "<i>(Xavfsizlik havolasi 10 daqiqa amal qiladi)</i>"
    )
    kb = panel_keyboard(login_url)
    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=kb, parse_mode="HTML")
        await event.answer()
    else:
        await event.answer(text, reply_markup=kb, parse_mode="HTML")


@router.message(Command("buy"))
@router.callback_query(F.data == "btn_buy")
async def buy_handler(event: Message | CallbackQuery, settings: Settings) -> None:
    msg = event.message if isinstance(event, CallbackQuery) else event
    await msg.answer_invoice(
        title="Pro tarif",
        description=f"{settings.plan_days} kun cheksiz post",
        payload="pro", currency="XTR",
        prices=[LabeledPrice(label="Pro", amount=settings.price)])
    if isinstance(event, CallbackQuery):
        await event.answer()


@router.message(Command("paysupport"))
async def pay_support_handler(message: Message, settings: Settings) -> None:
    await message.answer(f"To'lov bo'yicha yordam: {settings.support}")


@router.pre_checkout_query()
async def pre_checkout_handler(query: PreCheckoutQuery, settings: Settings) -> None:
    ok = query.invoice_payload == "pro" and query.total_amount == settings.price
    await query.answer(
        ok=ok, error_message=None if ok else "Narx o'zgargan, /buy bosing.")


@router.message(F.successful_payment)
async def paid_handler(
    message: Message, users: UserRepository, settings: Settings
) -> None:
    payment = message.successful_payment
    await users.add_payment(
        payment.telegram_payment_charge_id, message.from_user.id,
        payment.total_amount, settings.plan_days)
    await message.answer("Pro tarif faollashdi ✅")
