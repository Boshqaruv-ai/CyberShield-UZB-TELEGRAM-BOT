# CyberShield UZ — dasturni ishga tushirish va test qilish

Ushbu hujjatda loyihani ishga tushirish va test qilish uchun kerakli qadamlar jamlangan.

---

## 1. Tayyorgarlik (birinchi marta)

### 1.1. Kutubxonalar

Loyiha ildizida:

```bash
pip install -r requirements.txt
```

Virtual muhit tavsiya etiladi:

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / Mac:**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 1.2. Sozlamalar (.env)

1. `.env.example` dan `.env` yarating:
   - **Windows:** `Copy-Item .env.example .env`
   - **Linux/Mac:** `cp .env.example .env`

2. `.env` da majburiy maydonlarni to'ldiring:
   - **API_TOKEN** — BotFather dan olingan Telegram bot tokeni
   - **ADMIN_ID** — Sizning Telegram user ID (masalan [@userinfobot](https://t.me/userinfobot) orqali)

3. Ixtiyoriy (keyinroq sozlashingiz mumkin):
   - **DATA_DIR** — ma'lumotlar papkasi (sukut: loyiha ildizi)
   - **TRAP_BASE_URL** — tuzoq backend manzili (tuzoq ishlatish uchun)
   - **WEBAPP_BASE_URL** — WebApp hisobotlar uchun HTTPS manzil
   - **OPENAI_API_KEY** yoki **GROQ_API_KEY** — URL skannerda AI o'xshashlik uchun (bittasi yetarli)

### 1.3. Ma'lumotlar bazasini boshlash (ixtiyoriy)

Agar `users.db` yo'q bo'lsa, bot birinchi ishga tushganda avtomatik yaratadi. Qo'lda init qilmoqchi bo'lsangiz:

```bash
python scripts/seed_db.py
```

---

## 2. Dasturni ishga tushirish

### 2.1. Botni ishga tushirish

**Windows (PowerShell):**

```powershell
.\scripts\run_bot.ps1
```

**Linux / Mac yoki to'g'ridan-to'g'ri:**

```bash
python bot.py
```

Muvaffaqiyatli ishga tushsa terminalda "Bot ishga tushdi..." ko'rinadi. Telegram da botga `/start` yuboring — faqat `ADMIN_ID` (yoki avval staff ga qo'shilgan foydalanuvchi) kirishi mumkin.

**Eslatma:** Botni **faqat bitta joyda** (yoki bitta instance) ishga tushiring. Agar bir xil token bilan mahalliy va Railway da bir vaqtda ishga tushirsangiz, logda `TelegramConflictError: make sure that only one bot instance is running` chiqadi — bitta botni to'xtating.

### 2.2. Tuzoq backend (trap server)

Tuzoq havola (`/create_trap`) ishlashi uchun trap server ham ishlashi kerak. **Yangi terminal** oching:

**Windows:**

```powershell
.\scripts\run_trap.ps1
```

**Linux / Mac:**

```bash
uvicorn trap_server.app:app --host 0.0.0.0 --port 8080
```

`.env` da `TRAP_BASE_URL` ni shu server manziliga qo'ying (masalan `http://localhost:8080` yoki production da `https://trap.yourdomain.com`).

### 2.3. WebApp server (hisobotlar ro'yxati)

WebApp hisobotlar ro'yxati va "Grafik hisobot" tugmasi uchun WebApp serverini ishga tushiring. **Yana bir terminal** da:

```bash
# DATA_DIR bot bilan bir xil bo'lishi kerak (sukut: . yoki ./data)
set WEBAPP_DATA_DIR=./data   # Windows CMD
$env:WEBAPP_DATA_DIR="./data"  # PowerShell
python webapp_server.py
```

Sukutda port 5000 da ishlaydi. Production da HTTPS va `WEBAPP_BASE_URL` sozlashingiz kerak.

### 2.4. Hammasini bir vaqtda (Docker)

Agar Docker o'rnatilgan bo'lsa:

```bash
docker compose up -d
```

Bot, trap va WebApp (agar compose da bor bo'lsa) birga ishlaydi. `.env` ni to'ldiring; `DATA_DIR` va volume lar compose da ko'rsatilgan.

### 2.5. Railway (bulut)

Bot va tuzoq serverni [Railway](https://railway.com/) da bitta servis sifatida ishga tushirish mumkin — public URL avtomatik beriladi, tuzoq havolasi port ko'rinmasdan ishlaydi. Batafsil: [docs/RAILWAY.md](RAILWAY.md).

---

## 3. Test qilish

### 3.1. Avtomatik testlar (pytest)

**Windows (PowerShell):**

```powershell
.\scripts\test.ps1
```

**To'g'ridan-to'g'ri:**

```bash
pytest tests/ -v
```

yoki:

```bash
python -m pytest tests/ -v
```

Testlar `tests/` papkasida (masalan `test_apk_analyzer.py`, `test_bot_handlers.py`). Barcha testlar o'tishi kerak.

### 3.2. Lint va xavfsizlik tekshiruvi

- **Lint (kod uslubi):**  
  `.\scripts\lint.ps1` (Windows) yoki `ruff check .` (ruff o'rnatilgan bo'lsa)

- **Audit (dependency va secret):**  
  `.\scripts\audit.ps1` — `pip audit` va kod ichida token/admin ID qidiruv

### 3.3. Qo'lda (manual) tekshirish

Bot ishlaganda Telegram orqali quyidagilarni tekshiring:

| Qadam | Buyruq / harakat | Kutilgan natija |
|-------|-------------------|------------------|
| 1 | Botga kirish | `/start` — "Kirish taqiqlangan" (staff da bo'lmagan) yoki asosiy menyu (staff da bo'lgan) |
| 2 | Xodim qo'shish | Asosiy admin: `/add_staff 123456789` — "Yangi xodim qo'shildi" |
| 3 | Tuzoq havola | `/create_trap` — havola chiqadi; havolani brauzerda oching — "Yangi firibgar tuzoqqa tushdi!" (trap server ishlasa) |
| 4 | APK tahlil | `/scan_apk` → keyin .apk faylni document qilib yuboring — hisobot va (WEBAPP_BASE_URL bo'lsa) "Grafik hisobot (WebApp)" tugmasi |
| 5 | URL tekshiruv | `/scan_url` → keyin https://example.com — whois va (OPENAI yoki GROQ kaliti bo'lsa) AI o'xshashlik |
| 6 | Hisobotlar | `/reports` — WebApp ochiladi, ro'yxat va filtrlash (WEBAPP_BASE_URL va webapp server ishlasa) |
| 7 | Admin qo'shish | Asosiy admin: `/add_admin 987654321` — "Yangi admin qo'shildi"; keyin bu ID `/add_staff` ishlata oladi |
| 8 | Statistika | `/stats` — hodisalar soni; `/status` — bot holati va oxirgi activity |

### 3.4. APK tahlilni test qilish (20 MB va 48 MB)

| Test | Qanday | Nima qilish |
|------|--------|-------------|
| **Kichik APK (≤20 MB)** | Fayl (document) | Telegram da `/scan_apk` bosing, keyin .apk faylni **Fayl** (document) sifatida yuboring. Kichik APK olish: [F-Droid](https://f-droid.org) dan oddiy ilova, yoki [APKPure](https://apkpure.com) dan kichik o‘lchamli ilova. |
| **Katta APK (masalan 48 MB)** | Havola (link) | Faylni biror joyga yuklang va **to‘g‘ridan-to‘g‘ri yuklab olish havolasini** botga yuboring (max 100 MB). Quyidagi usullardan birini tanlang. |

**48 MB APK uchun havola olish usullari:**

1. **Transfer.sh (tezkor, hech qanday ro‘yxatdansiz)**  
   - [transfer.sh](https://transfer.sh) ga kiring, faylni tanlang yoki tortib tashlang.  
   - Yoki terminalda: `curl -T sizning.apk https://transfer.sh/sizning.apk`  
   - Chiqqan havolani nusxalab botga yuboring.

2. **Loyihadagi yuklash sahifasi (WebApp server ishlaganda)**  
   - Brauzerda oching: `https://tanishuvga-kirish-uz.up.railway.app/upload_apk`  
   - APK ni yuklang, ekranda chiqqan havolani nusxalab botga yuboring.  
   - Sozlash: `.env` da `UPLOAD_SECRET=...` (ixtiyoriy, parol qo‘yish uchun).

3. **0x0.st**  
   - [0x0.st](https://0x0.st) da faylni yuklang, direct linkni botga yuboring.

Bot havolani olgach, faylni yuklab (100 MB gachasi), tahlil qiladi va hisobot yuboradi.

---

## 4. Tez-tez uchraydigan muammolar

| Muammo | Yechim |
|--------|--------|
| "API_TOKEN va ADMIN_ID .env da to'ldirilishi shart" | `.env` da `API_TOKEN` va `ADMIN_ID` bo'sh emasligini tekshiring |
| "Kirish taqiqlangan" | Foydalanuvchi `staff` jadvalida bo'lishi kerak; asosiy admin avval `/add_staff YOUR_ID` qilsin |
| Tuzoq havola ochilganda hech narsa bo'lmayapti | Trap server ishlayotganini va `TRAP_BASE_URL` to'g'ri ekanini tekshiring |
| WebApp ochilmayapti | Telegram WebApp faqat HTTPS da ishlaydi; `WEBAPP_BASE_URL` va webapp server (port 5000 yoki reverse proxy) kerak |
| Pytest topilmadi | `pip install pytest pytest-asyncio` |

---

## 5. Qisqa buyruqlar xulosasi

| Vazifa | Buyruq |
|--------|--------|
| Botni ishga tushirish | `.\scripts\run_bot.ps1` yoki `python bot.py` |
| Tuzoq server | `.\scripts\run_trap.ps1` yoki `uvicorn trap_server.app:app --host 0.0.0.0 --port 8080` |
| WebApp server | `python webapp_server.py` |
| Testlar | `.\scripts\test.ps1` yoki `pytest tests/ -v` |
| Lint | `.\scripts\lint.ps1` |
| Audit | `.\scripts\audit.ps1` |

Batafsil: [DEVELOPMENT.md](DEVELOPMENT.md), [OPERATOR.md](OPERATOR.md).
