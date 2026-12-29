import re
import time
from datetime import datetime, timedelta, timezone

from aiogram import Bot, F, Router
from aiogram.enums import ChatType
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from app.bot.states.user.schedule_state import ScheduleState
from app.repositories.schedule_repo import ScheduleRepository
from app.services.subscription_service import is_admin

router = Router()
router.message.filter(F.chat.type == ChatType.PRIVATE)
TZ = timezone(timedelta(hours=5))


def parse_when(text: str) -> int | None:
    if text.lower() == "hozir":
        return int(time.time())
    now = datetime.now(TZ)
    try:
        date = datetime.strptime(f"{now.year} {text}", "%Y %d.%m %H:%M")
        date = date.replace(tzinfo=TZ)
        if date < now:
            date = date.replace(year=now.year + 1)
    except ValueError:
        return None
    return int(date.timestamp()) if date - now < timedelta(days=60) else None


@router.message(Command("post"))
async def begin(message: Message, state: FSMContext) -> None:
    await state.set_state(ScheduleState.channel)
    await message.answer("Kanal @username yoki -100... ID sini yuboring.")


@router.message(Command("queue"))
async def queue(message: Message, schedule: ScheduleRepository) -> None:
    lines = [
        f"#{j['id']} — {datetime.fromtimestamp(j['publish_at'], TZ):%d.%m %H:%M}"
        f" — {j['top_hours']}/{j['life_hours']}"
        for j in await schedule.pending(message.from_user.id)
    ]
    await message.answer(
        "\n".join(lines) + "\n\nBekor qilish: /del raqam"
        if lines else "Navbat bo'sh.")


@router.message(Command("del"))
async def delete(
    message: Message, command: CommandObject, schedule: ScheduleRepository
) -> None:
    raw = (command.args or "").lstrip("#")
    ok = raw.isdecimal() and await schedule.cancel(
        int(raw), message.from_user.id)
    await message.answer("O'chirildi." if ok else "Topilmadi: /del 5")


@router.message(ScheduleState.channel, F.text)
async def set_channel(message: Message, state: FSMContext, bot: Bot) -> None:
    text = message.text.strip()
    try:
        chat = await bot.get_chat(
            int(text) if text.lstrip("-").isdecimal() else text)
        allowed = chat.type == ChatType.CHANNEL and await is_admin(
            bot, chat.id, message.from_user.id
        ) and await is_admin(bot, chat.id, bot.id)
    except TelegramAPIError:
        allowed = False
    if not allowed:
        await message.answer("Siz ham, bot ham kanalda admin bo'lishi shart.")
        return
    await state.update_data(chat_id=chat.id)
    await state.set_state(ScheduleState.content)
    await message.answer(
        "Postni yuboring (matn, rasm yoki video). Chiqquncha o'chirmang.")


@router.message(ScheduleState.content)
async def set_content(message: Message, state: FSMContext) -> None:
    if message.media_group_id:
        await message.answer("Albom hozircha yo'q, bitta media yuboring.")
        return
    await state.update_data(source_id=message.message_id)
    await state.set_state(ScheduleState.when)
    await message.answer("Qachon? `hozir` yoki `25.12 18:00` (Toshkent).",
                         parse_mode="Markdown")


@router.message(ScheduleState.when, F.text)
async def set_when(message: Message, state: FSMContext) -> None:
    publish_at = parse_when(message.text.strip())
    if publish_at is None:
        await message.answer("Format: hozir yoki 25.12 18:00")
        return
    await state.update_data(publish_at=publish_at)
    await state.set_state(ScheduleState.kind)
    await message.answer(
        "Turi: oddiy post uchun 0, reklama uchun top/lenta (1/24, 2/48).")


@router.message(ScheduleState.kind, F.text)
async def set_kind(
    message: Message, state: FSMContext, schedule: ScheduleRepository
) -> None:
    text = message.text.strip()
    match = re.fullmatch(r"(\d{1,2})/(\d{1,2})", text)
    top, life = (int(match[1]), int(match[2])) if match else (0, 0)
    if text != "0" and not (match and top <= life and 0 < life <= 47):
        await message.answer("0 yoki 1/24 ko'rinishida (lenta ko'pi 47 soat).")
        return
    data = await state.get_data()
    await state.clear()
    await schedule.add(
        message.from_user.id, data["chat_id"], data["source_id"],
        data["publish_at"], top, life)
    await message.answer("Navbatga qo'shildi ✅ /queue")
