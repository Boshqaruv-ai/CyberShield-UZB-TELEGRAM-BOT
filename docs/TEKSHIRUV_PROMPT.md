# CyberShield UZ — to'liq tekshiruv va xato/kamchiliklarni tuzatish (AI Agent uchun prompt)

Quyidagi matnni AI agentga bering: dasturni TZ va loyiha qoidalariga muvofiq tekshirsin, xatolarni va kamchiliklarni aniqlasin va tuzatsin.

---

## Prompt (nusxalab agentga yuboring)

Sen CyberShield UZ loyihasini **to'liq tekshiruv** qiluvchi agent sifatida ishlaysan. Loyiha: Telegram bot (Aiogram) + tuzoq veb-sahifa (FastAPI) + APK tahlil, URL skanner, hisobotlar. Asosiy hujjatlar: `docs/TZ.md`, `AGENTS.md`, `.cursor/rules/project.mdc`, `security-acl.mdc`, `python-bot.mdc`.

**Vazifang:** Barcha asosiy modullarni ketma-ket tekshirib, xatolar, kamchiliklar va xavfsizlik zaifliklarini topish va **tuzatish** (kod o'zgartirish). Faqat hisobot yozib qolma — har bir topilgan muammo uchun aniq tuzatish kirit.

### 1. Bot (`bot.py` va bog'liq)

- **ACL va kirish:** Whitelist (`staff` jadvali) har bir handlerda tekshiriladimi? Ro'yxatda yo'q foydalanuvchiga faqat "Kirish taqiqlangan" va boshqa funksiya ishlamasin.
- **Activity log:** Har bir muhim harakat (cmd_start, add_staff, create_trap, scan_apk, scan_url, stats, status, reports, xodim/admin qo'shish/o'chirish) `activity.log` ga yoziladimi? Format: `{timestamp}Z | user_id={id} | {action} | {detail}`.
- **Admin tekshiruvi:** `/add_staff`, `/remove_staff`, `/add_admin`, `/remove_admin` faqat admin uchun; argument (ID) bo'lmasa yoki noto'g'ri bo'lsa tushunarli xabar.
- **Rate limit:** `services/rate_limit.py` — sukutiy sozlamalar (RATE_LIMIT_CMD, RATE_LIMIT_APK) loyihada qanday ishlatilayapti; kerak bo'lsa tuzatish.
- **Xabarlar va tugmalar:** Barcha foydalanuvchi ko'radigan matnlar o'zbek (Lotin); `/start` va bosh sahifa, menyu tugmalari, xato xabarlari izchil va tushunarli.
- **Create trap:** Tuzoq yaratilganda ikkita xabar (to'liq ko'rsatma + faqat havola); TRAP_BASE_URL ishlatiladi; havola format to'g'ri.
- **WebApp/Hisobotlar:** WEBAPP_BASE_URL bo'lsa hisobotlar havolasi to'g'ri; bo'lmasa stub yoki tushunarli xabar.
- **APK tahlil:** Yuklangan fayl hajmi (20 MB document limit, 100 MB URL), xato holatida foydalanuvchiga aniq xabar; C2/Token detektor va permissions tahlili ishlayaptimi.
- **URL skanner:** So'rov va javob xatolarida foydalanuvchiga tushunarli xabar; timeout va tarmoq xatolari ushlanadimi.
- **Stats/Status:** `/stats` va `/status` faqat xodim uchun; ma'lumotlar to'g'ri (events, DATA_DIR, loyiha vaqti).

### 2. Tuzoq server (`trap_server/app.py` va `static/trap_landing.html`)

- **Route tartibi:** `GET /api/trap_chat_messages` va boshqa `/api/*` route'lari catch-all `GET /{path_prefix}/{trap_id}` (trap_hit) dan **oldinga** ro'yxatda bo'lsin — aks holda 404.
- **Trap hit:** Faqat `TRAP_PATH` (masalan `meet`) va haqiqiy trap_id uchun 200 va HTML; boshqalar 404. IP, Geo, User-Agent yig'iladi; owner ga Telegram xabari ketadi.
- **trap_collect:** Forma ma'lumoti, ekran, referrer, vaqt, til, timezone, mobil, chat_message — owner ga yuboriladi va report saqlanadi; SQL injection yo'q (parametrli so'rovlar yoki safe format).
- **Maxfiy suhbat:** `trap_chat_send` — xabar xotiraga va SQLite (`trap_chat_messages` jadvali) ga yozilsin; `trap_chat_messages` GET — barcha xabarlar ts bo'yicha sort, cache'siz header; ikki kishi bir xil havolada xabarlarni ko'rishi kerak.
- **trap_media_upload:** Fayl hajmi cheklovi (masalan 50 MB), kengaytma tekshiruvi; python-multipart o'rnatilgan bo'lsin (requirements.txt).
- **Rate limit:** TRAP_RATE_LIMIT_PER_MIN asosida IP bo'yicha cheklov ishlayaptimi.
- **Landing sahifa:** Ro'yxatdan o'tgandan keyin sohta tanishlar (Dilnoza, Jasur, …) yashirin (hide-fake-chats); bir marta ro'yxatdan o'tgan foydalanuvchi keyingi safar to'g'ridan-to'g'ri chatga; Maxfiy suhbatda havolani nusxalash bloki; sohta chatda "Faqat siz ko'rasiz" tushuntirishi.
- **Input sanitizatsiya:** trap_id, client_id, form maydonlari — maxsus belgilar va injection uchun xavfsiz.

### 3. WebApp / hisobotlar

- `webapp_server.py` yoki trap serverdagi `/webapp`, `/api/reports` — 503/stub xabar to'g'ri; agar WebApp boshqa hostda bo'lsa, havola va tushuntirish aniq.

### 4. Xavfsizlik va konfiguratsiya

- Hech qanday token, parol yoki API kaliti kodda yoki commitda bo'lmasin; faqat `.env` va muhit o'zgaruvchilari.
- SQLite so'rovlari parametrli (placeholder) bo'lsin; foydalanuvchi kiritgan matn to'g'ridan-to'g'ri SQL ga qo'shilmasin.
- `activity.log` va `data/` papkasi `.gitignore` da bo'lsin.

### 5. Umumiy kod sifati

- Xato (exception) ushlanadigan joylarda logger yoki foydalanuvchiga tushunarli xabar; silent fail kamaytirilsin.
- Kerakli importlar mavjud; sintaksis xatosiz; linter (flake8/ruff/pylint) asosiy xatolarni ko'rsatmasin.
- TZ dagi barcha buyruqlar va modullar mavjud va ishlashga yaroqli (minimal tekshiruv).

**Chiqish:** Har bir topilgan muammo uchun qisqacha tavsif va qilingan tuzatish (fayl, qator, o'zgarish). Agar hech narsa topilmasa, buni ham yozing. Barcha o'zgarishlarni loyiha konvensiyasiga muvofiq (commit style: feat/fix/docs) qiling.

---

*Ushbu prompt `docs/TZ.md`, `AGENTS.md` va `.cursor/rules` dagi qoidalar asosida tuzilgan. Agent tekshiruvni boshlashdan oldin ushbu hujjatlarni o'qib chiqishi tavsiya etiladi.*
