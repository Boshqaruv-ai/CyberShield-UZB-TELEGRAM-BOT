# TO'LIQ TEXNIK VAZIFA (TZ): "CyberShield UZ" TIZIMI

## 1. LOYIHA HAQIDA UMUMIY MA'LUMOT

- **Nomi:** CyberShield UZ (Kiber-Qalqon O'zbekiston)
- **Maqsadi:** O'zbekiston kiber-makonida tarqalayotgan zararli APK fayllarni tahlil qilish, fishing havolalarni aniqlash va firibgarlarning raqamli izlarini (IP, Bot Token, C2) yig'ish.
- **Foydalanuvchilar:** Faqat ruxsat berilgan kiberxavfsizlik xodimlari.

## 2. KIRISH VA XAVFSIZLIK NAZORATI (ACL)

- **Admin Moduli:** Botning asosiy egasi yangi xodimlarni Telegram ID raqami orqali tizimga qo'shadi yoki o'chiradi.
- **Whitelist (Oq ro'yxat):** Botga kelgan har bir xabar birinchi navbatda `users_db` (SQLite) bazasidan tekshiriladi. Ro'yxatda yo'q foydalanuvchilar botning hech bir funksiyasidan foydalana olmaydi.
- **Log-tizimi:** Har bir xodimning harakati (qaysi vaqtda qaysi faylni tekshirdi) serverdagi `activity.log` fayliga yozib boriladi.

## 3. ASOSIY FUNKSIONAL MODULLAR

### 3.1. APK Tahlil Moduli (Malware Static Analysis)

- **Dekompyilyatsiya:** Androguard kutubxonasi yordamida APK faylning manifest va kodi tahlil qilinadi.
- **Permissions (Ruxsatnomalar):** Quyidagi xavfli ruxsatlar aniqlanadi:
  - READ_SMS / RECEIVE_SMS (Karta kodlarini o'g'irlash uchun)
  - READ_CONTACTS (Kontaktlarni o'g'irlash uchun)
  - RECORD_AUDIO / CAMERA (Josuslik uchun)
- **C2 Detektor:** Kod ichidan Telegram Bot Tokenlari (`[0-9]{9,10}:[a-zA-Z0-9_-]{35}`), Chat ID-lar va tashqi server URL-manzillari qidiriladi.
- **Xulosa:** Bot xodimga firibgarning ma'lumotlarni qayerga yuborayotganini (Bot manzili yoki Server IP) ko'rsatadi.

### 3.2. "Tuzoq Havola" Moduli (Honey-Link Generator)

- **Havola yaratish:** Xodim bot orqali firibgarga yuborish uchun niqoblangan havola yaratadi (masalan, `https://click-pay.tech/verify`).
- **Ma'lumot yig'ish (IP-Trapping):** Firibgar havolaga bossa, Ubuntu serverdagi Flask/FastAPI backend quyidagilarni yig'adi:
  - Real IP manzil (VPN ishlatayotgan bo'lsa ham WebRTC orqali tekshirish)
  - Geolokatsiya (Shahar, provayder)
  - User-Agent (Telefon modeli, brauzer versiyasi)
- **Bildirishnoma:** Yig'ilgan ma'lumotlar darhol bot orqali xodimga "Yangi firibgar tuzoqqa tushdi!" sarlavhasi bilan yuboriladi.

### 3.3. Fishing Skanner Moduli (URL Scanner)

- **Domen tahlili:** Havolaning yaratilgan sanasi (Whois) va hosting joylashuvi.
- **AI Vizualizatsiya:** Saytning skrinshoti olinadi va AI agenti (GPT-4o/Llama-3) orqali uning mashhur brendlarga (Payme, Click, My.gov.uz) o'xshashlik darajasi baholanadi.

## 4. TEXNIK TALABLAR (STACK)

- **Server:** Ubuntu 22.04 LTS (Docker o'rnatilgan holda)
- **Dasturlash tili:** Python 3.10+
- **Telegram kutubxonasi:** Aiogram 3.x (Asinxron ishlash uchun)
- **Veb-server:** Flask yoki FastAPI (Tuzoq havolalar uchun)
- **Ma'lumotlar bazasi:** SQLite (Sodda va tezkor)
- **Analiz vositalari:** Androguard, Whois, Requests

## 5. FOYDALANUVCHI INTERFEYSI (BOT MENYUSI)

| Buyruq | Tavsif |
|--------|--------|
| `/start` | Tizimga kirish va ruxsatni tekshirish |
| `/add_staff [ID]` | Yangi xodim qo'shish (faqat Admin uchun) |
| `/create_trap` | Tuzoq havola yaratish menyusi |
| `/scan_apk` | APK faylni yuklash va tahlil qilish |
| `/scan_url` | Fishing havolani tekshirish |
| `/stats` | Firibgarlar haqidagi umumiy statistika |

## 6. ISHGA TUSHIRISH (1–3 QADAMLAR)

### 1-qadam: Serverda kerakli kutubxonalarni o'rnatish

Barcha kerakli kutubxonalar uchun loyiha ildizidagi `requirements.txt` ishlatiladi:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3-pip python3-venv -y
pip3 install -r requirements.txt
```

To'liq ro'yxat (bot, veb-server, APK tahlil, fishing) va Ubuntu/venv buyruqlari: [DEVELOPMENT.md](DEVELOPMENT.md#kutubxonalar).

### 2-qadam: Bot kodi

`bot.py` — Admin ID qismiga o'zingizning Telegram ID-ingizni yozishingiz kerak. Sozlamalar: `API_TOKEN` va `ADMIN_ID` — `.env` orqali beriladi (qarang: `.env.example`).

### 3-qadam: Botni ishga tushirish

```bash
python3 bot.py
```

## 7. MCP (Cursor integratsiyalari)

- **Context7 (plugin-context7-context7):** Aiogram 3.x, FastAPI/Flask, Androguard kabi kutubxonalar uchun rasmiy hujjatlarni olish. Yangi xususiyat yozishda Cursor da Context7 MCP dan tegishli library docslarini so‘rang.
- **GitHub (plugin-github-github):** Repo, issue, PR bilan ishlash. Branch va commit konvensiyalari `.cursor/rules/project.mdc` da.

*Hujjat loyiha hujjatlashtirish rejasi asosida yaratilgan. To'liq kontekst uchun README.md va AGENTS.md ga qarang.*
