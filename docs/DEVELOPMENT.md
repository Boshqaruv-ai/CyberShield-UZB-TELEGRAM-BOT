# CyberShield UZ — ishlab chiqish yo'riqnomasi

## O'rnatish

1. Reponi klonlang.
2. `cp .env.example .env` (yoki nusxalang) va `API_TOKEN`, `ADMIN_ID` ni to'ldiring.
3. `pip install -r requirements.txt`
4. Ixtiyoriy: `python scripts/seed_db.py` — SQLite `users.db` ni init qilish.

## Kutubxonalar

- **Bot va veb-server:** aiogram (Telegram Bot API), Flask yoki FastAPI (tuzoq havolalar backend), uvicorn (FastAPI uchun).
- **APK tahlil:** androguard (dekompilyatsiya, manifest, ruxsatnomalar), pyaxmlparser (AndroidManifest.xml tezkor o'qish).
- **Tarmoq va fishing:** python-whois (Whois), requests (HTTP so'rovlar), beautifulsoup4 (HTML tahlil). URL skanner uchun ixtiyoriy: playwright (skrinshot), openai (GPT-4o brend o'xshashligi).
- **Ma'lumotlar va xavfsizlik:** sqlite3 (stdlib), python-dotenv (token va API kalitlar).

### URL skanner: skrinshot va AI (TZ 3.3)

AI brend o'xshashligi (Payme, Click, My.gov.uz) uchun `.env` da `OPENAI_API_KEY` belgilang. Skrinshot uchun Playwright va Chromium kerak:

```bash
pip install playwright
playwright install chromium
```

### Ubuntu: to'liq o'rnatish (terminal)

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3-pip python3-venv -y
pip3 install -r requirements.txt
```

Yoki paketlarni alohida:

```bash
pip3 install aiogram==3.4.1 flask fastapi uvicorn androguard python-whois requests python-dotenv pyaxmlparser beautifulsoup4
```

### Virtual environment (tavsiya etiladi)

Serverdagi boshqa tizim paketlari bilan to'qnashuvning oldini olish uchun venv ichida o'rnating:

**Linux / Mac:**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Keyin botni ishga tushirish: `python bot.py` (venv aktiv bo'lsa).

## Ishga tushirish (Ubuntu server)

Ubuntu serverida bot va tuzoq backend ni ishga tushirish — qisqa qadamlar:

1. **Tayyorgarlik**  
   `sudo apt update && sudo apt install -y python3 python3-pip python3-venv`  
   Reponi klonlang. `.env` yarating (`.env.example` dan): `API_TOKEN`, `ADMIN_ID`, ixtiyoriy `DATA_DIR`, `TRAP_BASE_URL` (tuzoq uchun, masalan `https://yourdomain.com` yoki `http://SERVER_IP:8080`), ixtiyoriy `SANDBOX_DIR` (APK sandbox).

2. **Virtuel muhit va kutubxonalar**  
   `python3 -m venv venv && source venv/bin/activate`  
   `pip install -r requirements.txt`

3. **Bot**  
   `python bot.py`  
   Orqa fonda: `nohup python bot.py &` yoki systemd/supervisor.

4. **Tuzoq server (trap)**  
   Bir xil `DATA_DIR` (users.db bot bilan ulashiladi). `.env` da `DATA_DIR=./data` (yoki bot bilan bir papka).  
   `uvicorn trap_server.app:app --host 0.0.0.0 --port 8080`  
   `TRAP_BASE_URL` ni shu server manziliga moslashtiring (reverse proxy bo'lsa HTTPS).

5. **APK uploads**  
   Bot birinchi APK qabul qilganda `uploads/` (yoki `SANDBOX_DIR/uploads`) avtomatik yaratiladi; qo'shimcha buyruq kerak emas.

6. **Tekshiruv**  
   Botda `/start`, `/create_trap` — havolani brauzerda oching — trap server IP/Geo/UA yig'adi, xodim chatida "Yangi firibgar tuzoqqa tushdi!" xabari keladi.  
   `/scan_apk` — .apk yuboring — hisobot va (agar `WEBAPP_BASE_URL` bo'lsa) WebApp tugmasi.

Docker ishlatilsa: `docker compose up -d`; `DATA_DIR` va `SANDBOX_DIR` volume orqali beriladi, trap va bot bir tarmoqda ishlaydi.

## Docker

Bot va ma'lumotlar bazasini konteynerda ishga tushirish (serverda xavfsiz va oson ko'chirish):

```bash
# .env ni to'ldiring (API_TOKEN, ADMIN_ID)
docker compose up -d
```

- **bot:** `DATA_DIR=/app/data`, `SANDBOX_DIR=/app/sandbox/apk` — ma'lumotlar va APK sandbox volume da.
- **webapp:** Hisobotlarni grafik ko'rinishda ko'rsatadi; port 5000. HTTPS uchun reverse proxy (nginx) va `WEBAPP_BASE_URL` sozlang.

## Sandbox (APK tahlil)

APK fayllar vaqtinchalik `uploads/` papkasida saqlanadi: `SANDBOX_DIR` belgilansa `SANDBOX_DIR/uploads`, aks holda `DATA_DIR/uploads`. Tahlil tugagach fayl avtomatik o'chiriladi. `SANDBOX_DIR` (masalan Docker da `/app/sandbox/apk`) belgilansa, yuklangan APK faqat shu sandbox ichida ochiladi. Server boshqa fayllariga ta'sir qilmaydi.

## Telegram WebApp

Tuzoq havola va APK tahlil hisobotlarini grafik ko'rinishda ko'rish uchun:

1. `WEBAPP_BASE_URL` ni HTTPS manzilga o'rnating (masalan `https://yourdomain.com`).
2. WebApp serverini ishga tushiring: `python webapp_server.py` (yoki Docker da `webapp` servisi).
3. Bot hisobotdan keyin "Grafik hisobot (WebApp)" tugmasini ko'rsatadi. Telegram ichida ochiladi.

## Auto-Backup

Har kuni `users.db` va `activity.log` avtomatik arxivlanib admin (ADMIN_ID) shaxsiy chatiga yuboriladi. Vaqt: sukut bo'yicha 03:00 UTC. Sozlash: `BACKUP_HOUR`, `BACKUP_MINUTE` (.env). Backup xato bo'lsa admin ga Telegram orqali xabar yuboriladi.

## Activity log rotatsiya

`activity.log` hajmi cheklangan: sukut bo'yicha 2 MB dan oshganda avtomatik rotatsiya (activity.log.1, .2, …; eng ko'p 5 ta nusxa). Sozlash: `ACTIVITY_LOG_MAX_BYTES`, `ACTIVITY_LOG_BACKUP_COUNT` (.env).

## Skriptlar

| Skript | Vazifa |
|--------|--------|
| `scripts/run_bot.ps1` | Botni ishga tushirish (.env yuklanadi) |
| `scripts/run_trap.ps1` | Tuzoq backend (trap_server, port 8080). TRAP_BASE_URL .env da (masalan http://server:8080) |
| `scripts/lint.ps1` | Lint (Ruff tavsiya etiladi) |
| `scripts/test.ps1` | Pytest testlar |
| `scripts/audit.ps1` | Dependency va secret tekshiruvi |
| `scripts/seed_db.py` | users.db ni boshlang'ich holatga keltirish |

Windows da: `.\scripts\run_bot.ps1`. Linux/Mac da: `python bot.py` (loyiha ildizida).

## Git hooks o'rnatish

Pre-commit hook lint va secret tekshiruvini avtomatik bajaradi.

### Linux / Mac / Git Bash (Windows)

```bash
cp scripts/hooks/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

Keyin har bir `git commit` da:
- Ruff (yoki py_compile) ishlaydi
- Kod ichida `API_TOKEN = "..."` yoki `ADMIN_ID = 123456` kabi qatorlar qidiriladi; topilsa commit rad etiladi

### Faqat Windows (PowerShell)

Agar Git Bash ishlatmasangiz, `.git/hooks/pre-commit` ni PowerShell skripti qilib yozishingiz mumkin — `scripts/audit.ps1` va `scripts/lint.ps1` ni chaqiruvchi. Yoki Git for Windows o'rnatib, yuqoridagi bash yo'riqnomasini ishlating.

## Cursor va MCP

- **Context7:** Aiogram, FastAPI, Androguard hujjatlarini olish uchun Cursor da Context7 MCP dan foydalaning (qarang: [docs/TZ.md](TZ.md) bo'lim 7).
- **Qoidalar:** `.cursor/rules/` — project, python-bot, security-acl. **Skills:** `.cursor/skills/` — cybershield-context, security-audit, apk-url-modules.

## Boshqa

- `activity.log` va `.env` ni hech qachon repoga commit qilmaslik kerak. `.gitignore` da qo'shing: `activity.log`, `.env`.
