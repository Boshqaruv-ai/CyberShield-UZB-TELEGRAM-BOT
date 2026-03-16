# CyberShield UZ (Kiber-Qalqon O'zbekiston)

O'zbekiston kiber-makonida zararli APK tahlili, fishing havola aniqlash va firibgar raqamli izlarini (IP, Bot Token, C2) yig'ish uchun maxsus Telegram bot tizimi. Faqat ruxsat berilgan kiberxavfsizlik xodimlari ishlatadi.

## Imkoniyatlar

- **APK tahlil** — Androguard orqali xavfli ruxsatlar, C2/Token/Chat ID aniqlash
- **Tuzoq havola** — Honey-link yaratish, IP/Geo/User-Agent yig'ish, bot orqali bildirishnoma
- **Fishing skanner** — URL Whois, skrinshot, AI orqali brend o'xshashligi (Payme, Click, My.gov.uz)

## Texnologiyalar

- Python 3.10+
- Aiogram 3.x (Telegram bot)
- Flask yoki FastAPI (tuzoq backend)
- SQLite (whitelist va loglar)

## O'rnatish

1. Reponi klonlang yoki fayllarni yuklang.
2. `.env.example` ni `.env` ga nusxalang va `API_TOKEN`, `ADMIN_ID` ni to'ldiring.
3. `pip install -r requirements.txt`
4. Botni ishga tushiring: `python bot.py`

Batafsil: [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) va [docs/TZ.md](docs/TZ.md).

## Docker, WebApp, Backup

- **Docker:** `docker compose up -d` — bot va ma'lumotlar bazasi konteynerda; ma'lumotlar volume da saqlanadi.
- **Sandbox:** APK tahlil izolyatsiya qilingan papkada (Docker da `SANDBOX_DIR`).
- **Telegram WebApp:** Hisobotlarni grafik ko'rinishda ko'rish — `WEBAPP_BASE_URL` (HTTPS) va `python webapp_server.py`.
- **Auto-backup:** Har kuni 03:00 UTC da `users.db` va `activity.log` admin chatiga yuboriladi.

## Xavfsizlik

- Kirish faqat whitelist (SQLite `users.db`) orqali.
- Admin faqat `ADMIN_ID` egasi; yangi xodimlar `/add_staff [ID]` orqali qo'shiladi.
- Barcha harakatlar `activity.log` ga yoziladi.
- Token va maxfiy ma'lumotlar faqat `.env` da; repoda commit qilmaslik kerak.

## Loyiha strukturasi

```
├── docs/          # TZ, DEVELOPMENT
├── .cursor/       # rules, skills, commands
├── scripts/       # run_bot, lint, test, audit, hooks
├── bot.py         # Asosiy Telegram bot
├── AGENTS.md      # Agent konfiguratsiyalari
└── requirements.txt
```

## Ishlab chiqish

- **Cursor:** Context7 MCP dan Aiogram/FastAPI hujjatlarini olish tavsiya etiladi.
- **Lint:** `scripts/lint.ps1` (yoki `ruff check .`)
- **Test:** `scripts/test.ps1` (yoki `pytest`)
- **Audit:** `scripts/audit.ps1` — dependency va secret tekshiruvi
