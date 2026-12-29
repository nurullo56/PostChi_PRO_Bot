# 📨 PostChi PRO Bot

> Telegram kanallari uchun interaktiv viktorinalar, Pop-up Alert javobli testlar, ko'p tugmali yo'naltiruvchi postlar va rejalashtirilgan nashrlarni boshqaruvchi professional bot tizimi.

---

## 🚀 Asosiy Imkoniyatlar

- **🧠 Interaktiv Viktorinalar va Testlar**:
  - Matn, rasm yoki video biriktirilgan postlar.
  - To'g'ri/noto'g'ri javoblarni Pop-up Alert (modal bildirishnoma) orqali ko'rsatish.
  - Kanalga a'zolikni talab qilish (majburiy obuna himoyasi).
- **🔗 Ko'p Tugmali Yo'naltiruvchi Postlar (`/linkpost`)**:
  - Bir nechta URL tugmalari bilan postlar yaratish va inline qidiruv orqali ulashish.
- **📢 Kanallarni Tezkor Boshqarish (`/channels`)**:
  - 1-klikda kanal qo'shish (forward qilingan xabar yoki @username/ID orqali).
  - Admin huquqlarini avtomatik tekshirish.
- **⏰ Postlarni Rejalashtirish (`/post`, `/queue`, `/del`)**:
  - Belgilangan vaqtda kanalga avtomatik chiqarish.
  - Belgilangan muddatdan so'ng xabarni avtomatik o'chirish.
- **📊 Veb Boshqaruv Paneli (`/panel`)**:
  - FastAPI va Chart.js asosidagi qulay analitika paneli.
  - Obunachilar dinamikasi, ko'rishlar soni va eng faol soatlar tahlili.
- **👑 Admin Paneli va Xabar Tarqatish (`/admin`)**:
  - Foydalanuvchilar va kanallar statistikasi.
  - Barcha bot a'zolariga ommaviy xabar yuborish (broadcast).

---

## 🛠 Texnologiyalar

- **Python 3.11+**
- **Aiogram 3.x** — Asinxron Telegram bot frameworki
- **Aiosqlite** — Asinxron SQLite drayveri (WAL rejimida)
- **FastAPI + Uvicorn** — Veb-analitika paneli va API
- **Telethon** — Kanal statistikalarini yig'ish xizmati

---

## 📂 Loyiha Tuzilmasi

```
PostChi_PRO_Bot/
├── app/
│   ├── bot/
│   │   ├── filters/              # Bot filtrlari (IsAdmin)
│   │   ├── handlers/             # Marshrutlar (user/ va admin/)
│   │   ├── keyboards/            # Klaviaturaiar (user/*_kb.py va admin/*_kb.py)
│   │   └── states/               # FSM holatlari (user/*_state.py va admin/*_state.py)
│   │
│   ├── core/                     # Yadro sozlamalari, DB sxemasi va xavfsizlik
│   ├── repositories/             # Ma'lumotlar bazasi qatlami (*_repo.py)
│   ├── services/                 # Fon va yordamchi xizmatlar (*_service.py)
│   ├── web/                      # Veb boshqaruv paneli (FastAPI va HTML)
│   └── main.py                   # Asosiy ishga tushirish nuqtasi
│
├── .env.example                  # Namuna konfiguratsiya fayli
├── .gitignore                    # Xavfsizlik va kesh filtrlari
├── requirements.txt              # Kerakli kutubxonalar ro'yxati
└── run.bat                       # Windows muhitida tezkor ishga tushirish
```

---

## ⚙️ O'rnatish va Ishga Tushirish

### 1. Repozitoriyni yuklab olish
```bash
git clone https://github.com/nurullo56/PostChi_PRO_Bot.git
cd PostChi_PRO_Bot
```

### 2. Virtual muhit yaratish va kutubxonalarni o'rnatish
```bash
python -m venv .venv
source .venv/bin/activate   # Linux / macOS
.venv\Scripts\activate      # Windows

pip install -r requirements.txt
```

### 3. Muhit o'zgaruvchilarini sozlash
`.env.example` faylidan nusxa olib, `.env` faylini yarating va qiymatlarni to'ldiring:
```env
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
SECRET_KEY=juda-uzun-tasodifiy-maxfiy-kalit-yozing-32+
WEB_URL=http://127.0.0.1:8000
PRICE_STARS=150
SUPPORT=@admin_username
ADMIN_IDS=7293959501
```

### 4. Botni ishga tushirish
```bash
python -m app.main
```
Windows foydalanuvchilari uchun:
```cmd
run.bat
```

---

## 🔒 Xavfsizlik Eslatmasi
Hech qachon `.env` faylingizni yoki uning ichidagi `BOT_TOKEN` hamda `SECRET_KEY` kalitlarini ommaviy repozitoriyga joylamang. Ular `.gitignore` orqali himoyalangan.
