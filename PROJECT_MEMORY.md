# 🧠 PROJECT MEMORY (PostChi_PRO_Bot)

Uşbu fayl loyiha tuzilmasi, modullari va ularning aniq vazifalarini saqlaydi.

## 📂 Loyiha tuzilmasi va modullar vazifasi (100% To'liq Modulli Arxitektura)

### 🚀 Asosiy kirish nuqtasi
- 📄 `app/main.py` — Asosiy kiriş nuqtasi; Bot, Dispatcher (barcha repositorylar ulanişi), Uvicorn veb-serveri va fon xizmatlarini (collector, scheduler) boşqaradi.

### 🤖 Bot qatlami (`app/bot/`)
- 📁 `app/bot/filters/`
  - 📄 `app/bot/filters/admin.py` — Admin huquqini tekşiruvçi `IsAdmin` filtri (`users_repo.ADMINS` bilan bog'langan).
  - 📄 `app/bot/filters/__init__.py` — Bot filtrlari paketi eksporti.
- 📁 `app/bot/states/`
  - 📁 `app/bot/states/admin/`
    - 📄 `app/bot/states/admin/broadcast_state.py` — Admin xabar tarqatiş FSM holati (`BroadcastState`, `Broadcast`).
    - 📄 `app/bot/states/admin/__init__.py` — Admin holatlari eksporti.
  - 📁 `app/bot/states/user/`
    - 📄 `app/bot/states/user/channels_state.py` — Kanal qöşiş FSM holati (`AddChannelState`, `AddChannel`).
    - 📄 `app/bot/states/user/ai_quiz_state.py` — Gemini AI orqali viktorina yaratish FSM holati (`AIQuizState`, `AIQuiz`).
    - 📄 `app/bot/states/user/posts_state.py` — Yangi viktorina/test posti yaratish FSM holati (`NewPostState`, `NewPost`).
    - 📄 `app/bot/states/user/links_state.py` — Yönaltiruvçi reklamali post yaratish FSM holati (`LinkPostState`, `LinkPost`).
    - 📄 `app/bot/states/user/schedule_state.py` — Rejalashtirilgan post yaratish FSM holati (`ScheduleState`).
    - 📄 `app/bot/states/user/__init__.py` — Foydalanuvçi holatlari eksporti.
  - 📄 `app/bot/states/__init__.py` — Barcha FSM holatlar eksporti.
- 📁 `app/bot/keyboards/`
  - 📁 `app/bot/keyboards/admin/`
    - 📄 `app/bot/keyboards/admin/admin_kb.py` — Admin paneli boshqaruv klaviaturasi (`admin_panel_keyboard`).
    - 📄 `app/bot/keyboards/admin/__init__.py` — Admin klaviaturalari eksporti.
  - 📁 `app/bot/keyboards/user/`
    - 📄 `app/bot/keyboards/user/common_kb.py` — Bosh menyu reply/inline klaviaturasi (`start_keyboard`).
    - 📄 `app/bot/keyboards/user/ai_quiz_kb.py` — AI mavzulari, preview va tasdiqlash klaviaturalari (`ai_quiz_topics_keyboard`, `build_ai_options_keyboard`, `ai_quiz_confirm_keyboard`).
    - 📄 `app/bot/keyboards/user/channels_kb.py` — Kanallarni tanlash va yangi kanal qo'shish klaviaturalari (`channels_selection_keyboard`, `my_channels_keyboard`).
    - 📄 `app/bot/keyboards/user/posts_kb.py` — Viktorina variantlari, yakunlash va preview klaviaturalari (`build_options_keyboard`, `finish_options_keyboard`, `confirm_publish_keyboard`).
    - 📄 `app/bot/keyboards/user/links_kb.py` — Yo'naltiruvchi post tugmalari, yakunlash va tezkor link qo'llash klaviaturalari (`build_link_keyboard`, `finish_link_keyboard`, `quick_link_keyboard`).
    - 📄 `app/bot/keyboards/user/__init__.py` — Foydalanuvchi klaviaturalari eksporti.
  - 📄 `app/bot/keyboards/__init__.py` — Barcha klaviaturalar eksporti.
- 📁 `app/bot/handlers/`
  - 📁 `app/bot/handlers/user/`
    - 📄 `app/bot/handlers/user/start.py` — `/start`, `/cancel` buyruqlari va bosh menyu tugmalari.
    - 📄 `app/bot/handlers/user/ai_quiz.py` — `/aiquiz` buyrug'i va `btn_aiquiz` orqali Gemini AI bilan avtomatik viktorina yaratish, preview va kanalga tasdiqlab chiqarish.
    - 📄 `app/bot/handlers/user/channels.py` — `/channels` buyrug'i, kanaldan xabar uzatish (forward) yoki @username orqali kanal saqlash va tekshirish.
    - 📄 `app/bot/handlers/user/quiz_posts.py` — `/newpost` viktorina postlari (matn, rasm yoki video bilan), Pop-up Alert javoblari va Preview logikasi.
    - 📄 `app/bot/handlers/user/link_posts.py` — `/linkpost` ko'p tugmali yo'naltiruvchi postlar yaratish va kanaldagi interaktiv callbacklar.
    - 📄 `app/bot/handlers/user/schedule.py` — `/post`, `/queue`, `/del` rejalashtirilgan postlarni boshqarish.
    - 📄 `app/bot/handlers/user/billing.py` — `/buy`, `/panel`, `/paysupport` va Telegram Stars to'lovlari.
    - 📄 `app/bot/handlers/user/inline.py` — `@bot kod` inline ulashish qidiruvi.
    - 📄 `app/bot/handlers/user/__init__.py` — Foydalanuvchi routerlarini birlashtiruvchi `user_router`.
  - 📁 `app/bot/handlers/admin/`
    - 📄 `app/bot/handlers/admin/panel.py` — `/admin` buyrug'i va umumiy statistika ko'rsatish.
    - 📄 `app/bot/handlers/admin/broadcast.py` — Barcha bot foydalanuvchilariga xabar tarqatish (broadcast).
    - 📄 `app/bot/handlers/admin/__init__.py` — Admin routerlarini birlashtiruvchi `admin_router` (`IsAdmin` filtri bilan himoyalangan).
  - 📄 `app/bot/handlers/__init__.py` — Barcha routerlarni birlashtiruvchi `main_router`.

### 🗄 Ma'lumotlar bazasi qatlami (`app/repositories/`)
- 📄 `app/repositories/users_repo.py` — Foydalanuvchilar, limitlar, doimiy bepul Pro (`7293959501`), to'lovlar va admin statistikasi (`UserRepository`, `ADMINS`).
- 📄 `app/repositories/channels_repo.py` — Kanallar va ularning adminlari bo'yicha DB amallari (`ChannelRepository`).
- 📄 `app/repositories/posts_repo.py` — Viktorina postlari va kliklar statistikasi bo'yicha DB amallari (`PostRepository`).
- 📄 `app/repositories/referrals_repo.py` — Ko'p tugmali yo'naltiruvchi postlar va ularning inline kodlari (`ReferralRepository`).
- 📄 `app/repositories/links_repo.py` — Interaktiv Pop-up Alert tugmalari bo'yicha DB amallari (`LinkRepository`).
- 📄 `app/repositories/schedule_repo.py` — Rejalashtirilgan postlar navbati (`jobs`) bo'yicha DB amallari (`ScheduleRepository`).
- 📄 `app/repositories/statistics_repo.py` — Veb-panel analitikasi va metrikalari bo'yicha DB amallari (`StatisticsRepository`, `StatsRepository`).
- 📄 `app/repositories/__init__.py` — Barcha repositorylarni qulay eksport qilish.

### ⚙️ Fon xizmatlari (`app/services/`)
- 📄 `app/services/ai_service.py` — Google Gemini AI orqali kanal va mavzu asosida avto-viktorina (savol, variantlar, pop-up alertlar) generatsiya qilish xizmati (`generate_channel_quiz`).
- 📄 `app/services/scheduler_service.py` — Rejalashtirilgan postlarni vaqtida chiqarish va muddatidan so'ng o'chirish xizmati (`run_scheduler`).
- 📄 `app/services/analytics_service.py` — Telethon orqali statistikani yig'uvchi fon xizmati (`run_collector`).
- 📄 `app/services/subscription_service.py` — Foydalanuvchi va botning kanaldagi a'zolik yoki adminlik maqomini tekshirish (`is_admin`, `is_member`).
- 📄 `app/services/notifier_service.py` — Bot ishga tushganda yoki to'xtatilganda adminlarga avtomatik xabarnoma yuborish xizmati (`notify_bot_status`, `notify_admins`).
- 📄 `app/services/bot_profile_service.py` — Botning Bio, Description va buyruqlar menyusini Telegram serveriga avtomatik sozlash (`setup_bot_profile`).
- 📄 `app/services/streaming_service.py` — Telegram Bot API v10.1+ ning `sendMessageDraft` metodi orqali jonli matn oqimi (streaming), "O'ylayapman" (Thinking...) animatsiyasi va Stop tugmasi xizmati (`show_thinking_draft`, `update_message_draft`, `SendMessageDraft`).
- 📄 `app/services/__init__.py` — Barcha servislar eksporti.

### 🔒 Yadro sozlamalari (`app/core/`)
- 📄 `app/core/config.py` — `.env` faylidan sozlamalarni (`Settings`) o'qish va tekshirish.
- 📄 `app/core/db.py` — `aiosqlite` orqali SQLite bazasiga ulanish va barcha jadvallarni markaziy yaratish (`SCHEMA`).
- 📄 `app/core/security.py` — Veb-panel uchun xavfsiz bir martalik HMAC tokenlarni yaratish.
- 📄 `app/core/__init__.py` — Yadro modullari eksporti.

### 🌐 Veb boshqaruv paneli (`app/web/`)
- 📄 `app/web/api.py` — Veb-statistika paneli API marshrutlari.
- 📄 `app/web/index.html` — Veb-panel interfeysi.
- 📄 `app/web/__init__.py` — Veb ilova eksporti.

### 🛠 Skriptlar va Rejalar
- 📄 `requirements.txt` — Loyiha kutubxonalari ro'yxati.
- 📄 `run.bat` — Windows muhitida botni ishga tushirish skripti.
- 📄 `PLAN.md` — Modullashtirish va tizim yangilanishlari hujjati.
- 📄 `STREAMING_AI_PLAN.md` — Telegram Bot API Streaming va "O'ylayapman" integratsiyasi rejasi.
- 📄 `README.md` — Loyihani ishga tushirish va sozlash qo'llanmasi.
