# CyberShield UZ — operator (xodim) yo'riqnomasi

Bot faqat whitelist (staff) ro'yxatidagi foydalanuvchilar uchun ishlaydi. Barcha harakatlar `activity.log` ga yoziladi.

## Buyruqlar

### `/start`
Tizimga kirish va asosiy menyu. Kirish ruxsati tekshiriladi.

---

### `/scan_apk` — APK tahlili
**Qanday ishlatiladi:** Buyruqni yuboring, keyin **document** sifatida APK faylni yuklang (max 50 MB, .apk).

**Nima aniqlanadi:**
- Xavfli ruxsatnomalar (SMS, kontakty, mikrofon, kamera)
- Bot tokenlar va Chat ID lar (C2 indikatorlar)
- Tashqi URL lar (server manzillari)

**Misol:** `/scan_apk` → "APK tahlil: faylni yuboring" → faylni document qilib yuboring.

---

### `/create_trap` — Tuzoq havola
**Qanday ishlatiladi:** Buyruqni yuboring. Bot sizga firibgarga yuborish uchun maxsus havola beradi. Firibgar havolani ochganda uning IP, geolokatsiya va User-Agent ma'lumotlari sizga Telegram orqali yuboriladi.

**Talab:** Tuzoq backend ishlashi va `.env` da `TRAP_BASE_URL` sozlangan bo'lishi kerak. Havola bosiladigan va port (8080) ko'rinmasin bo'lishi uchun public URL ishlating (ngrok yoki serverdagi domen). `TRAP_PATH=meet` (yoki `profile`) qo'ysangiz havola tanishuv sayti ko'rinishida bo'ladi: `https://domen.uz/meet/xxx`.

---

### `/scan_url` — Fishing havolani tekshirish
**Qanday ishlatiladi:** Buyruqni yuboring, keyin tekshirish kerak bo'lgan **havolani** (https://...) matn sifatida yuboring.

**Nima aniqlanadi:**
- Domen whois (yaratilgan sana, registrar, mamlakat)
- HTTP holat va sahifa sarlavhasi
- AI orqali Payme / Click / My.gov.uz ga o'xshashlik (OPENAI_API_KEY yoki GROQ_API_KEY .env da sozlangan bo'lsa)

**Misol:** `/scan_url` → "Havolani yuboring" → `https://shubhali-site.uz` yuboring. Tahlil tugagach, "Grafik hisobot (WebApp)" tugmasi orqali bitta hisobotni WebApp da ko'rishingiz mumkin.

---

### `/reports` — Hisobotlar ro'yxati (WebApp)
**Qanday ishlatiladi:** Buyruqni yuboring yoki `/start` da "Hisobotlar (WebApp)" tugmasini bosing. WebApp ochiladi — barcha APK, URL va tuzoq hisobotlari ro'yxati filtrlash bilan (Hammasi / APK / URL / Tuzoq). Har bir qatordan "Ko'rish" orqali bitta hisobotni oching.

**Talab:** `.env` da `WEBAPP_BASE_URL` (HTTPS) va WebApp serveri ishlashi kerak.

---

### `/add_staff [ID]` — Yangi xodim qo'shish (Admin)
**Qanday ishlatiladi:** Format: `/add_staff` bo'sh joy va **Telegram user ID** (faqat raqam). Buyruqni barcha adminlar (asosiy admin va qo'shimcha adminlar) bajarishi mumkin.

**Misol:** `/add_staff 987654321`

Telegram ID ni bilish: [@userinfobot](https://t.me/userinfobot) ga yuboring, u ID ni qaytaradi.

---

### `/remove_staff [ID]` — Xodimni o'chirish (Admin)
**Qanday ishlatiladi:** Format: `/remove_staff` bo'sh joy va **user ID**. Asosiy adminni (ADMIN_ID) va o'zingizni o'chirish mumkin emas.

**Misol:** `/remove_staff 987654321`

---

### `/add_admin [ID]` — Yangi admin qo'shish (faqat asosiy admin)
**Qanday ishlatiladi:** Faqat asosiy administrator (.env dagi ADMIN_ID) bajaradi. Format: `/add_admin` bo'sh joy va **Telegram user ID**. Bu foydalanuvchi adminlar ro'yxatiga qo'shiladi va keyin xodim qo'shish/o'chirish qilishi mumkin. Agar u staff da bo'lmasa, avtomatik staff ga ham qo'shiladi.

**Misol:** `/add_admin 987654321`

---

### `/remove_admin [ID]` — Adminlikni olib tashlash (faqat asosiy admin)
**Qanday ishlatiladi:** Faqat asosiy administrator bajaradi. Berilgan ID adminlar ro'yxatidan chiqariladi (u oddiy xodim bo'lib qoladi, staff dan o'chirilmaydi). Asosiy adminni (ADMIN_ID) adminlikdan olib bo'lmaydi.

**Misol:** `/remove_admin 987654321`

---

### `/stats` — Statistika
Oxirgi 30 kun uchun hodisalar soni (scan_apk, scan_url, trap_hit va b.) ko'rsatiladi.

---

### `/status` — Bot holati
Bot ishlayotganini, ma'lumotlar papkasini va oxirgi activity yozuvini ko'rsatadi.

---

## Tez-tez so'raladigan savollar

**Rate limit:** Juda ko'p buyruq yuborsangiz "Juda ko'p so'rov" xabari chiqadi. Bir necha soniya kuting. APK yuklash alohida cheklangan (masalan 5 daqiqada 3 ta).

**Tuzoq havola ishlamayapti:** `TRAP_BASE_URL` .env da to'g'ri va tuzoq serveri (trap) ishlayotganini tekshiring: `docker compose ps` yoki `python -m uvicorn trap_server.app:app --port 8080`.

**AI o'xshashlik ko'rinmayapti:** URL skannerda AI bo'limi uchun `.env` da `OPENAI_API_KEY` (skrinshot + vision) yoki `GROQ_API_KEY` (matn asosida, tez) belgilang. OPENAI uchun skrinshot: `playwright install chromium`.
