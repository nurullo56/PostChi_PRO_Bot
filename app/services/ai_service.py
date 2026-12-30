import asyncio
import json
import logging
import re
from typing import Any

logger = logging.getLogger(__name__)


def _clean_json_text(raw_text: str) -> str:
    """Markdown bloklaridan toza JSON matnini ajratib oladi."""
    text = raw_text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        return match.group(1).strip()
    return text


def _generate_quiz_sync(api_key: str, channel_title: str, topic: str = "") -> dict[str, Any]:
    """Gemini API orqali sinxron tarzda viktorina generatsiya qiladi."""
    if not api_key:
        return {
            "success": False,
            "error": (
                "Gemini API kaliti topilmadi. Iltimos, <code>.env</code> faylida "
                "<code>GEMINI_API_KEY</code> ni to'ldiring.\n\n"
                "Kalitni bepul olish: https://aistudio.google.com/app/apikey"
            ),
        }

    from google import genai
    from google.genai import types

    topic_prompt = topic.strip() if topic and topic.strip().lower() != "avto" else "Kanal yo'nalishi va mavzusiga mos eng qiziqarli fakt yoki savol"

    prompt = (
        f"Kanal nomi: {channel_title}\n"
        f"Mavzu: {topic_prompt}\n\n"
        "Vazifa: Telegram kanali obunachilari uchun juda qiziqarli, jalb qiluvchi bitta viktorina (test savoli) tuzing.\n"
        "Talablar:\n"
        "1. Savol o'zbek tilida, qiziqarli va emojilar bilan boyitilgan bo'lsin.\n"
        "2. Jami 3 ta yoki 4 ta variant bering.\n"
        "3. Faqat 1 ta variant to'g'ri (is_correct=true), qolganlari noto'g'ri (is_correct=false) bo'lsin.\n"
        "4. Har bir variant uchun 'alert' matni (bosilganda chiqadigan popup izoh) yozing:\n"
        "   - To'g'ri variant bosilganda: 'To'g'ri javob! 🎉 [qisqa qiziq izoh yoki fakt]'\n"
        "   - Noto'g'ri variant bosilganda: 'Afsuski noto'g'ri ❌ [to'g'ri javob haqida qisqa ma'lumot]'\n"
        "5. Variant matni (text) 45 belgidan, alert matni esa 180 belgidan oshmasin.\n"
        "6. Javobni FAQAT quyidagi JSON formatida qaytaring, ortiqcha so'z yozmang:\n"
        "{\n"
        '  "question": "Savol matni...",\n'
        '  "options": [\n'
        '    {"text": "Variant 1", "alert": "To\'g\'ri javob! 🎉 ...", "is_correct": true},\n'
        '    {"text": "Variant 2", "alert": "Afsuski noto\'g\'ri ❌ ...", "is_correct": false},\n'
        '    {"text": "Variant 3", "alert": "Afsuski noto\'g\'ri ❌ ...", "is_correct": false}\n'
        "  ]\n"
        "}"
    )

    models_to_try = [
        "gemini-3.5-flash-lite",
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-flash-latest",
    ]
    last_error = ""

    try:
        # types.HttpOptions da timeout millisekundlarda o'lchanadi (20000 ms = 20 sekund)
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=20000,
                retry_options=types.HttpRetryOptions(
                    attempts=3,
                    initial_delay=1.5,
                    
                    http_status_codes=[429, 500, 502, 503, 504],
                ),
            ),
        )
    except Exception as exc:
        logger.error("Gemini client yaratishda xato: %s", exc)
        return {
            "success": False,
            "error": f"Gemini API mijozini ishga tushirib bo'lmadi: {exc}",
        }

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.7,
                ),
            )
            raw_text = response.text or ""
            clean_text = _clean_json_text(raw_text)
            data = json.loads(clean_text)

            if "question" in data and "options" in data and len(data["options"]) >= 2:
                # Variantlarni tartibini tekshirish va tozalash
                clean_options = []
                for opt in data["options"]:
                    clean_options.append({
                        "text": str(opt.get("text", "")).strip()[:45],
                        "alert": str(opt.get("alert", "")).strip()[:190],
                        "is_correct": bool(opt.get("is_correct", False)),
                    })
                return {
                    "success": True,
                    "question": str(data["question"]).strip(),
                    "options": clean_options,
                    "model": model_name,
                }
        except Exception as err:
            last_error = str(err)
            logger.warning("Gemini model %s xatosi: %s", model_name, err)
            # 403 Forbidden yoki ruxsat yo'qligi aniqlansa, qolgan modellarni behuda kutmasdan darhol to'xtatamiz
            if "403" in last_error or "Forbidden" in last_error or "not allowed by policy" in last_error:
                break
            continue

    # Agar barcha modellar xato bersa
    if "403" in last_error or "Forbidden" in last_error or "not allowed by policy" in last_error:
        user_msg = (
            "⚠️ <b>Gemini API xatoligi (403 Forbidden):</b>\n\n"
            "Ushbu API kalit bilan generatsiya qilishga ruxsat berilmagan yoki cheklov mavjud.\n"
            "Iltimos, yangi bepul kalit oling:\n"
            "👉 https://aistudio.google.com/app/apikey\n\n"
            "So'ng <code>.env</code> faylida <code>GEMINI_API_KEY</code> qiymatini yangilang."
        )
    elif "429" in last_error or "ResourceExhausted" in last_error:
        user_msg = "⚠️ Gemini API da so'rovlar limiti tugadi (429). Birozdan so'ng qayta urinib ko'ring."
    else:
        user_msg = f"⚠️ Gemini AI bilan bog'lanishda xatolik yuz berdi: {last_error}"

    return {
        "success": False,
        "error": user_msg,
    }


async def generate_channel_quiz(
    api_key: str, channel_title: str, topic: str = ""
) -> dict[str, Any]:
    """Asinxron ravishda Gemini orqali kanal uchun viktorina yaratadi."""
    return await asyncio.to_thread(_generate_quiz_sync, api_key, channel_title, topic)


def _consult_channel_ideas_sync(api_key: str, user_interest: str) -> dict[str, Any]:
    """Foydalanuvchi qiziqishiga ko'ra kanal yo'nalishlari, logo va post g'oyalarini tuzadi."""
    if not api_key:
        return {
            "success": False,
            "error": (
                "Gemini API kaliti topilmadi. Iltimos, <code>.env</code> faylida "
                "<code>GEMINI_API_KEY</code> ni to'ldiring."
            ),
        }

    from google import genai
    from google.genai import types

    prompt = (
        f"Foydalanuvchi yangi Telegram kanal ochmoqchi. Uning qiziqishi yoki sohasi: '{user_interest.strip()}'.\n\n"
        "Vazifangiz: U uchun eng ommabop, istiqbolli va daromad keltira oladigan 3 tadan 4 tagacha aniq kanal yo'nalishini ishlab chiqing.\n"
        "Har bir yo'nalish uchun quyidagilarni o'zbek tilida tayyorlang:\n"
        "1. title: Yo'nalish nomi va qisqa shiori (masalan: '1. Amaliy Kundalik Psixologiya 🧠')\n"
        "2. audience: Maqsadli auditoriyasi kimlar (masalan: 'Talabalar, stressni yengmoqchi bo'lganlar, yoshlar')\n"
        "3. names: 3 ta jarangdor, esda qolarli kanal nomlari (@username ga mos)\n"
        "4. logo_idea: Logo uchun g'oya (qanday ranglar, ramzlar yoki uslub mos keladi)\n"
        "5. bio: Kanal tavsifi (Bio) uchun 1-2 qatorli chiroyli matn\n"
        "6. post_ideas: Dastlabki 3 ta post uchun qiziqarli g'oyalar (mavzu va qisqa tavsif)\n\n"
        "Javobni FAQAT quyidagi JSON formatida qaytaring, boshqa so'z yozmang:\n"
        "{\n"
        '  "ideas": [\n'
        "    {\n"
        '      "title": "...",\n'
        '      "audience": "...",\n'
        '      "names": ["...", "...", "..."],\n'
        '      "logo_idea": "...",\n'
        '      "bio": "...",\n'
        '      "post_ideas": ["...", "...", "..."]\n'
        "    }\n"
        "  ]\n"
        "}"
    )

    models_to_try = [
        "gemini-3.5-flash-lite",
        "gemini-3.8-flash",
        "gemini-3.5-flash",
        "gemini-flash-latest",
    ]
    last_error = ""

    try:
        # types.HttpOptions da timeout millisekundlarda o'lchanadi (25000 ms = 25 sekund)
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=25000,
                retry_options=types.HttpRetryOptions(
                    attempts=3,
                    initial_delay=1.5,
                    http_status_codes=[429, 500, 502, 503, 504],
                ),
            ),
        )
    except Exception as exc:
        logger.error("Gemini client yaratishda xato: %s", exc)
        return {
            "success": False,
            "error": f"Gemini API xatoligi: {exc}",
        }

    for model_name in models_to_try:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.75,
                ),
            )
            raw_text = response.text or ""
            clean_text = _clean_json_text(raw_text)
            data = json.loads(clean_text)

            if "ideas" in data and isinstance(data["ideas"], list) and len(data["ideas"]) >= 1:
                return {
                    "success": True,
                    "ideas": data["ideas"],
                    "model": model_name,
                }
        except Exception as err:
            last_error = str(err)
            logger.warning("Gemini model %s xatosi: %s", model_name, err)
            if "403" in last_error or "Forbidden" in last_error or "not allowed by policy" in last_error:
                break
            continue

    return {
        "success": False,
        "error": f"⚠️ Gemini AI orqali maslahat tayyorlashda xatolik yuz berdi: {last_error}",
    }


async def consult_channel_ideas(
    api_key: str, user_interest: str
) -> dict[str, Any]:
    """Asinxron ravishda Gemini orqali yangi kanal yo'nalishlari va logo/post g'oyalarini beradi."""
    return await asyncio.to_thread(_consult_channel_ideas_sync, api_key, user_interest)


__all__ = ["generate_channel_quiz", "consult_channel_ideas"]
