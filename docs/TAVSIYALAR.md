# CyberShield UZ — qo'shimcha tavsiyalar (tahlil)

TZ va hozirgi kod asosida quyidagi qo'shimchalar tavsiya etiladi: ustuvorlik va qiyinlik bo'yicha.

---

## 1. TZ da rejalashtirilgan, hali bo'lmagan modullar

| Modul | TZ bo'limi | Vazifa | Ustuvorlik |
|-------|------------|--------|------------|
| **Tuzoq havola** | 3.2 | `/create_trap` — niqoblangan havola yaratish; Flask/FastAPI backend: IP, Geo, User-Agent yig'ish; bot orqali "Yangi firibgar tuzoqqa tushdi!" bildirishnoma | Yuqori |
| **URL skanner** | 3.3 | `/scan_url` — Whois (domen sana, hosting); skrinshot + AI (GPT-4o/Llama) orqali Payme/Click/My.gov.uz o'xshashligi | Yuqori |
| **Statistika** | 5 | `/stats` — firibgarlar/tuzoq/APK tahlillar bo'yicha umumiy statistika (sanaga, tipga qarab) | O'rta |

**Taklif:** Avval **Tuzoq havola** (Phase 3), keyin **URL skanner** (Phase 4), oxirida **/stats** va admin panelni yaxshilash (Phase 5).

---

## 2. Admin va ACL kengaytmalari

- **Xodimni o'chirish:** TZ da "qo'shadi **yoki o'chiradi**" — `/remove_staff [ID]` yoki `/del_staff [ID]` (faqat Admin). `staff` jadvalidan `DELETE` qilish.
- **Ruxsatlar darajasi (ixtiyoriy):** Kelajakda "faqat APK", "faqat tuzoq" kabi rollar kerak bo'lsa — `staff` jadvaliga `role` ustuni va handlerlarda tekshiruv.

**Taklif:** `/remove_staff [ID]` ni qo'shish — TZ ga muvofiqlik va operativ boshqaruv uchun yetarli.

---

## 3. Xavfsizlik va barqarorlik

| Tavsiya | Maqsad |
|---------|--------|
| **Rate limit** | Bir xodimdan buyruq/APK yuklash tezligini cheklash (masalan daqiqada 5 ta buyruq, 3 ta APK) — botni suiiste'moldan himoya. |
| **APK hajmi env orqali** | `MAX_APK_SIZE_MB` ni `.env` da berish (sukut 50). |
| **activity.log rotatsiya** | Log fayl hajmi oshmasligi uchun `logging.handlers.RotatingFileHandler` yoki tashqi `logrotate`. |
| **Tuzoq backend: rate limit** | Tuzoq URL ga kirishlarda IP/daqiqa limit — DDoS yoki ortiqcha trafikni kamaytirish. |

**Taklif:** Rate limit (bot buyruqlari) va APK hajmini env dan o'qishni birinchi navbatda qo'shish; log rotatsiya va tuzoq rate limit keyingi bosqichda.

---

## 4. Monitoring va operatsiyalar

- **Sog'lik tekshiruvi:** `/ping` yoki `/status` (faqat staff) — "Bot ishlayapti", `DATA_DIR` mavjudligi, oxirgi activity sanasi.
- **Xavfli hodisa bildirishnomasi:** Tuzoq havolaga kirish yoki APK da yuqori xavf topilganda admin ga alohida qisqa xabar (masalan "Tuzoqqa tushdi: IP=...").
- **Backup xato bildirishnomasi:** Kunlik backup muvaffaqiyatsiz tugasa admin ga xabar (yoki log orqali).

**Taklif:** `/status` (yoki `/ping`) va tuzoq/APK uchun admin ga qisqa bildirishnoma — operativ reaksiya uchun foydali.

---

## 5. Test va sifati

- **Unit testlar:** `services/apk_analyzer.py` — `analyze_apk()` (mock APK yoki kichik test APK), `format_report()`, regexlar.
- **Integration:** Bot handlerlar uchun aiogram test (message simulate) — kamida `/start`, `/scan_apk` (document) va whitelist rad etish.
- **CI:** GitHub Actions (yoki boshqa CI) — `ruff`, `pytest`, `pip audit` har commit/PR da.

**Taklif:** APK analyzer uchun pytest va whitelist/start uchun bitta integration test — refaktor va yangi modullar uchun asos bo'ladi.

---

## 6. WebApp va hisobotlar

- **Tuzoq natijalari WebApp da:** Tuzoq havolaga kirish paytida yig'ilgan ma'lumotlarni ham `report_store` ga yozib, WebApp da "Tuzoq hisoboti" ko'rinishida ko'rsatish.
- **URL skanner hisoboti:** `/scan_url` natijasini ham saqlab, WebApp da Whois + AI o'xshashlikni ko'rsatish.
- **Hisobotlar ro'yxati:** WebApp da "Oxirgi N ta hisobot" (APK / tuzoq / URL) — bitta sahifada filtrlash.

**Taklif:** Phase 3 va 4 da tuzoq va URL hisobotlarini ham `report_store` + WebApp orqali chiroyli ko'rsatish rejalashtirish.

---

## 7. Tashqi integratsiyalar (ixtiyoriy)

- **VirusTotal (yoki shunga o'xshash) API:** APK hash (SHA256) yuborib, zararlilik skorini hisobotga qo'shish. API kalit va rate limit e'tiborga olinadi.
- **GeoIP:** Tuzoq kirishda IP dan mamlakat/shahar (maxsus GeoIP DB yoki bepul API) — hozir "Geolokatsiya" TZ da tilga olingan.

**Taklif:** Birinchi navbatda tuzoq backend va GeoIP (yoki tayyor geo API) ni TZ 3.2 ga muvofiq qilish; VirusTotal keyinroq qo'shish mumkin.

---

## 8. Hujjatlar va foydalanuvchi tajribasi

- **Inline yordam:** Har bir buyruqda "Qanday ishlatiladi" (qisqa) — masalan `/create_trap` bosilganda birinchi xabarda 1–2 qator ko'rsatma.
- **Xato xabarlarini yaxshilash:** APK yuklanmasa, "Fayl .apk bo'lishi kerak" kabi aniq, o'zbekcha xabar.
- **docs/OPERATOR.md:** Operator (xodim) uchun qisqa yo'riqnoma — buyruqlar, misollar, tuzoq/URL dan foydalanish.

**Taklif:** Inline ko'rsatma va OPERATOR.md — xodimlar uchun tez kirish.

---

## Ustuvorlik jadvali (qisqacha)

| Tartib | Qo'shimcha | Sabab |
|--------|------------|--------|
| 1 | Tuzoq havola moduli (Phase 3) | TZ 3.2 — asosiy funksiya |
| 2 | URL skanner (Phase 4) | TZ 3.3 — fishing aniqlash |
| 3 | `/remove_staff` | TZ da "o'chiradi" talabi |
| 4 | `/stats` | TZ 5 — statistika |
| 5 | Rate limit (bot) | Xavfsizlik |
| 6 | `/status` yoki `/ping` | Monitoring |
| 7 | Unit/integration testlar | Sifat va refaktor |
| 8 | WebApp: tuzoq/URL hisobotlari | Foydalanuvchi tajribasi |
| 9 | Log rotatsiya, backup xato bildirishnoma | Barqarorlik |
| 10 | VirusTotal / GeoIP (ixtiyoriy) | Tahlil chuqurligi |

Agar keyingi qadamni aniqlashtirmoqchi bo'lsangiz, "Phase 3 (tuzoq) dan boshla" yoki "avval /remove_staff va rate limit" deb yozing — shu bo'yicha batafsil reja beraman.
