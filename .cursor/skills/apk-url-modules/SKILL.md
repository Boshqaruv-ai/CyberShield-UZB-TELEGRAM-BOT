---
name: apk-url-modules
description: CyberShield UZ APK tahlil, tuzoq havola va fishing skanner modullari bo'yicha yo'riqnoma. Trigger: APK tahlil, tuzoq havola, fishing skaner, Androguard, honey-link.
---

# APK, tuzoq havola va URL skanner modullari

## Qachon ishlatiladi

- "APK tahlil", "tuzoq havola", "fishing skaner", "Androguard" yoki "honey-link" so'zlarida yoki shu modullar uchun kod yozishda.

## APK tahlil moduli (TZ 3.1)

- **Androguard:** APK manifest va kod tahlili.
- **Xavfli ruxsatlar:** READ_SMS, RECEIVE_SMS, READ_CONTACTS, RECORD_AUDIO, CAMERA — aniqlanadi va xodimga ko'rsatiladi.
- **C2 detektor:** Kod ichidan:
  - Telegram Bot Token: regex `[0-9]{9,10}:[a-zA-Z0-9_-]{35}`
  - Chat ID va tashqi server URL lari qidiriladi.
- **Xulosa:** Firibgar ma'lumotlarni qayerga yuborayotgani (Bot yoki Server) ko'rsatiladi.

## Tuzoq havola moduli (TZ 3.2)

- **Havola:** Xodim bot orqali niqoblangan havola yaratadi (masalan https://click-pay.tech/verify).
- **Backend (Flask/FastAPI):** Firibgar havolaga kirganda yig'iladi:
  - Real IP (WebRTC tekshiruvi mumkin)
  - Geolokatsiya (shahar, provayder)
  - User-Agent (telefon/brauzer)
- **Bildirishnoma:** Ma'lumotlar bot orqali xodimga "Yangi firibgar tuzoqqa tushdi!" sarlavhasi bilan yuboriladi.

## Fishing skanner moduli (TZ 3.3)

- **Domen:** Whois — yaratilgan sana, hosting joylashuvi.
- **Vizualizatsiya:** Sayt skrinshoti + AI (GPT-4o/Llama-3) orqali mashhur brendlarga (Payme, Click, My.gov.uz) o'xshashlik darajasi.

## Umumiy

- Har bir modul ishlatilganda activity.log ga yozuv qo'shilsin (kim, qaysi fayl/URL tekshirdi).
- Qoidalar: [project.mdc](.cursor/rules/project.mdc), [security-acl.mdc](.cursor/rules/security-acl.mdc).
