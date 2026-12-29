import json

from aiogram import Router
from aiogram.types import (
    InlineKeyboardButton, InlineKeyboardMarkup, InlineQuery,
    InlineQueryResultArticle, InputTextMessageContent,
)

from app.repositories.referrals_repo import ReferralRepository

router = Router()


@router.inline_query()
async def handle_inline_query(query: InlineQuery, referrals: ReferralRepository) -> None:
    code = query.query.strip()
    if not code:
        return
    ref_post = await referrals.get_referral_post(code)
    if not ref_post:
        return

    buttons_data = json.loads(ref_post["buttons_json"])
    kb_rows: list[list[InlineKeyboardButton]] = []
    curr_row: list[InlineKeyboardButton] = []
    all_short = all(len(b.get("text", "")) <= 14 for b in buttons_data)
    for b in buttons_data:
        btn = InlineKeyboardButton(text=b["text"], url=b["url"])
        if all_short:
            curr_row.append(btn)
            if len(curr_row) == 2:
                kb_rows.append(curr_row)
                curr_row = []
        else:
            kb_rows.append([btn])
    if curr_row:
        kb_rows.append(curr_row)

    item = InlineQueryResultArticle(
        id=code,
        title="Postni yuborish",
        description="Postni yuborish uchun shu yerga bosing",
        input_message_content=InputTextMessageContent(
            message_text=ref_post["text"]
        ),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=kb_rows)
    )
    await query.answer([item], cache_time=1)
