# CyberShield UZ — loyiha holati hisoboti

Loyiha hozirgi holati bo‘yicha batafsil hisobot (TZ, kod va hujjatlar asosida).

---

## 1. Hozirgacha nimalar qilindi?

### Bajarilgan texnik ishlar va yozilgan kodlar

| Bo‘lim | Nima qilindi |
|--------|-------------------------------|
| **Kirish va ACL** | Whitelist (`users.db` → `staff` jadvali), faqat ro‘yxatdagi foydalanuvchilar botdan foydalanadi. Admin: `ADMIN_ID` (env). |
| **Admin moduli** | `/add_staff [ID]` — xodim qo‘shish; `/remove_staff [ID]` — xodimni o‘chirish (faqat Admin). |
| **Activity log** | Har bir muhim harakat `activity.log` ga yoziladi. Format: `{timestamp}Z \| user_id=… \| action \| detail`. Rotatsiya: 2 MB, 5 nusxa (`RotatingFileHandler`). |
| **Rate limit** | `services/rate_limit.py`: buyruqlar uchun daqiqada N ta, APK yuklash uchun alohida limit (env: `RATE_LIMIT_CMD`, `RATE_LIMIT_APK`). |
| **APK tahlil (Phase 2)** | `services/apk_analyzer.py`: Androguard, xavfli ruxsatlar, Bot Token/Chat ID/URL regex, `APKReport` + `format_report`. Bot: `/scan_apk`, document handler, sandbox (`SANDBOX_DIR`), hajm cheklovi `MAX_APK_SIZE_MB`. |
| **Tuzoq havola (Phase 3)** | `trap_server/app.py` (FastAPI): `/t/<trap_id>` — IP, Geo (ip-api.com), User-Agent yig‘ish; owner ga Telegram xabar; IP bo‘yicha rate limit (daqiqada 20). Bot: `/create_trap`, `traps` jadvali, `TRAP_BASE_URL`. |
| **URL/Fishing skanner (Phase 4)** | `services/url_scanner.py`: Whois, HTTP status/title, skrinshot (Playwright), AI brend o‘xshashligi (OpenAI). Bot: `/scan_url` + matndan URL ajratib tahlil, `scan_url`/`format_url_report`. |
| **Statistika** | `/stats` — oxirgi 30 kun `events` jadvalidan tip bo‘yicha hisoblash. |
| **Monitoring** | `/status` — bot holati, `DATA_DIR`, oxirgi activity qatori. |
| **Backup** | `services/backup.py`: kunlik zip (`users.db`, `activity.log`) admin ga yuboriladi (03:00 UTC, APScheduler). Xato bo‘lsa admin ga xabar. |
| **WebApp hisobotlar** | `services/report_store.py` (reports.db), `webapp_server.py` (Flask): APK/URL hisobotlari saqlanadi, bot "Grafik hisobot (WebApp)" tugmasi orqali ochiladi. Tuzoq hisoboti ham `save_report(..., "trap", ...)` bilan yoziladi. |
| **Docker** | `Dockerfile`, `docker-compose.yml` — bot, ma'lumotlar volume, APK sandbox, webapp server. |
| **Skriptlar** | `scripts/run_bot.ps1`, `scripts/run_trap.ps1`, `scripts/lint.ps1`, `scripts/test.ps1`, `scripts/audit.ps1`, `scripts/seed_db.py`, `scripts/hooks/pre-commit` (lint + secret tekshiruv). |
| **Testlar** | `tests/test_apk_analyzer.py`, `tests/test_bot_handlers.py`, `conftest.py`. |
| **Hujjatlar** | `docs/TZ.md`, `docs/DEVELOPMENT.md`, `docs/OPERATOR.md`, `docs/TAVSIYALAR.md`, `.cursor/rules` (project, python-bot, security-acl), `.cursor/skills` (apk-url-modules, cybershield-context, security-audit). |

TZ da ko‘zda tutilgan asosiy modullar (ACL, APK, Tuzoq, URL skanner, stats, activity log, admin) va TAVSIYALAR dagi ko‘p bandlar (rate limit, `/remove_staff`, `/status`, log rotatsiya, backup, tuzoq rate limit, WebApp/report_store) amalga oshirilgan.

---

## 2. Loyihaning qaysi bosqichidamiz?

Roadmap (TZ + TAVSIYALAR) bo‘yicha:

| Faza | Mazmuni | Holat |
|------|---------|--------|
| **Phase 1** | Kirish, whitelist, activity log, Admin (add/remove staff) | Yakunlangan. |
| **Phase 2** | APK tahlil (Androguard, ruxsatlar, Token/Chat ID/C2) | Yakunlangan. |
| **Phase 3** | Tuzoq havola (honey-link, IP/Geo/UA, bildirishnoma) | Yakunlangan. |
| **Phase 4** | URL skanner (Whois, skrinshot, AI o‘xshashlik) | Yakunlangan. |
| **Phase 5** | Statistika yaxshilash, monitoring, WebApp kengaytmalari | Qisman: `/stats` va `/status` bor; TAVSIYALAR dagi "admin panelni yaxshilash", "oxirgi N ta hisobot ro‘yxati" va boshqa kengaytmalar navbatda. |

Xulosa: 1–4-fazalar TZ talablariga muvofiq bajarilgan, 5-faza (stats/monitoring/WebApp) boshlangan va keyingi qadamlar uchun joy qoldi.

---

## 3. Hozirgi kod struktura

### Asosiy papkalar va fayllar

```
├── bot.py                 # Asosiy bot: sozlamalar, init_db, handlerlar, backup scheduler
├── trap_server/app.py     # Tuzoq backend (FastAPI): /t/<trap_id>
├── webapp_server.py       # Hisobotlar WebApp (Flask)
├── services/
│   ├── apk_analyzer.py    # APK statik tahlil (Androguard, regex)
│   ├── url_scanner.py     # URL/Whois/skrinshot/AI
│   ├── rate_limit.py      # Buyruq/APK rate limit
│   ├── backup.py          # Kunlik backup zip
│   └── report_store.py    # reports.db — hisobotlarni saqlash
├── scripts/               # run_bot, run_trap, lint, test, audit, seed_db, hooks
├── tests/                 # pytest (apk_analyzer, bot_handlers)
└── docs/                  # TZ, DEVELOPMENT, OPERATOR, TAVSIYALAR
```

### Ishlatiladigan kutubxonalar (asosan requirements.txt)

| Kategoriya | Kutubxona | Vazifasi |
|------------|-----------|----------|
| Bot | aiogram ≥3.4.1 | Asinxron Telegram bot |
| Veb | Flask, FastAPI, uvicorn | Tuzoq backend (FastAPI), WebApp (Flask) |
| APK | androguard, pyaxmlparser | Dekompilatsiya, manifest, ruxsatlar |
| Tarmoq/tahlil | python-whois, requests, beautifulsoup4 | URL skanner: Whois, HTTP, HTML |
| Ixtiyoriy | playwright, openai | Skrinshot, AI brend o‘xshashligi |
| Boshqa | python-dotenv, apscheduler, pytest / pytest-asyncio | Sozlamalar, kunlik backup, testlar |

### Botning "yurak" jarayoni

1. **Ishga tushish:** `main()` — `init_db()`, `_schedule_backup()`, `dp.start_polling(bot)`.
2. **Har bir xabar:** Avvalo `is_staff(user_id)` — whitelist; yo‘q bo‘lsa "Kirish taqiqlangan". Keyin `check_rate_limit(user_id, key)` — limit oshsa "Juda ko‘p so‘rov". Handler bajariladi, kerak bo‘lsa `log_activity(...)` va `log_event(...)`.
3. **Buyruqlar:** `/start`, `/add_staff`, `/remove_staff`, `/create_trap`, `/scan_apk`, `/scan_url`, `/stats`, `/status` — hammasi `bot.py` da, ACL va rate limit bir xil tartibda.
4. **APK:** Document → `handle_apk_document` → sandboxda yuklash → `analyze_apk()` → `format_report()` → (ixtiyoriy) `save_report` + WebApp tugmasi.
5. **URL:** Matndan URL ajratiladi → `scan_url()` → `format_url_report()` → (ixtiyoriy) `save_report`.
6. **Tuzoq:** Bot `traps` jadvaliga yozadi, havola `TRAP_BASE_URL/t/<trap_id>`. Firibgar kirsa — `trap_server` IP/Geo/UA yig‘adi, `save_report`, owner ga Telegram, `events` ga `trap_hit`.

Ma'lumotlar: `users.db` (staff, events, traps), `reports.db` (hisobotlar), `activity.log` (rotatsiya bilan).

---

## 4. Keyingi qadamlar nima bo‘lishi kerak?

TAVSIYALAR va TZ ga qarab navbatdagi ishlar:

| Ustuvorlik | Qadam | Foyda |
|------------|--------|--------|
| 1 | **WebApp kengaytirish** — "Oxirgi N ta hisobot" ro‘yxati, APK/URL/tuzoq filtrlari (TAVSIYALAR §6). | Barcha hisobotlarni bitta joyda ko‘rish, operativ qidiruv. |
| 2 | **Statistika yaxshilash** — sanaga/tipga qarab grafik yoki batafsil jadval (`/stats` yoki WebApp da). | Trendlar, hisobot turlari bo‘yicha tahlil. |
| 3 | **Unit/integration testlarni kengaytirish** — URL skanner, tuzoq endpoint, rate limit (TAVSIYALAR §5). | Refaktor va yangi funksiyalarda regressiyani kamaytirish. |
| 4 | **Tuzoq/URL input sanitizatsiyasi** — TZ va security-acl: maxsus belgilar, injection (TAVSIYALAR §3). | Xavfsizlik standartiga to‘liq muvofiqlik. |
| 5 | **VirusTotal (yoki shunga o‘xshash) integratsiya** — APK hash yuborib skor (ixtiyoriy, TAVSIYALAR §7). | Tahlil chuqurligi. |

Amaliyotda: avval **WebApp da hisobotlar ro‘yxati + filtrlash** ni qo‘shish yoki **/stats ni sanaga/tipga batafsil qilish** dan biri keyingi modul sifatida tanlanishi mumkin.

---

## 5. Xavfsizlik bo‘yicha nimalar ko‘zda tutilgan?

| Choraning nomi | Qanday amalga oshirilgan |
|----------------|---------------------------|
| **Whitelist (ACL)** | Kirish faqat `staff` jadvalidan; boshqalar uchun faqat "Kirish taqiqlangan". |
| **Admin boshqaruvi** | Yangi xodim faqat `ADMIN_ID` egasi tomonidan `/add_staff`; o‘chirish faqat `/remove_staff` (o‘zini o‘chirish taqiqlangan). |
| **Activity log** | Barcha muhim harakatlar `activity.log` ga (user_id, vaqt, action, detail); rotatsiya 2 MB / 5 nusxa. |
| **Maxfiy ma'lumotlar** | Token/admin ID kodda qattiq yozilmasligi: `.env` (API_TOKEN, ADMIN_ID); `scripts/audit.ps1` va pre-commit da pattern qidiruv. |
| **Rate limit (bot)** | Buyruq va APK yuklash tezligi cheklangan; bot suiiste'moldan himoya. |
| **Rate limit (tuzoq)** | Tuzoq URL da IP bo‘yicha daqiqada 20 so‘rov — DDoS va ortiqcha trafikni kamaytirish. |
| **APK sandbox** | Yuklangan APK faqat `SANDBOX_DIR` da ochiladi (Docker da `/app/sandbox/apk`), tahlildan keyin o‘chiriladi. |
| **Audit skripti** | `scripts/audit.ps1`: `pip audit` + kod ichida API_TOKEN/ADMIN_ID/password pattern tekshiruvi. |
| **Pre-commit** | Lint + secret tekshiruv — commit oldidan xavfsizlik va kod sifati. |

TZ va `.cursor/rules/security-acl.mdc` da ko‘zda tutilgan: whitelist, faqat Admin tomonidan qo‘shish/o‘chirish, activity log, tuzoq backend da rate limit — bular qo‘llanilgan. Tuzoq/URL kiritilgan matn uchun sanitizatsiya (injection) keyingi qadam sifatida qo‘shilishi mumkin.

---

## Xulosa

- **Nima qilindi:** ACL, admin (add/remove staff), activity log (rotatsiya), rate limit (bot + tuzoq), APK moduli, tuzoq moduli, URL skanner, `/stats`, `/status`, backup, WebApp hisobotlar, Docker, testlar, skriptlar va hujjatlar — TZ dagi asosiy modullar va TAVSIYALAR dagi ko‘p bandlar bajarilgan.
- **Qaysi bosqichda:** 1–4-fazalar yakunlangan, 5-faza (stats/monitoring/WebApp kengaytmalari) boshlangan.
- **Kod struktura:** Aiogram 3.x + FastAPI (tuzoq) + Flask (WebApp), SQLite (users.db, reports.db), services (apk, url, rate_limit, backup, report_store) — "yurak" jarayoni yuqorida qisqacha keltirilgan.
- **Keyingi qadam:** WebApp da hisobotlar ro‘yxati/filtrlash yoki `/stats` ni batafsil qilish; keyin testlar va sanitizatsiya.
- **Xavfsizlik:** Whitelist, faqat Admin boshqaruvi, activity log, env orqali secret, rate limit (bot va tuzoq), APK sandbox, audit va pre-commit — loyiha to‘g‘ri yo‘nalishda va TZ xavfsizlik talablariga mos.

---

*Hujjat: loyiha holati hisoboti. Yangilanish: hujjat yaratilgan sana.*
