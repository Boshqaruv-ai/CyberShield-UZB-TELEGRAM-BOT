---
name: cybershield-context
description: CyberShield UZ loyihasi uchun TZ va kontekstni qo'llash. Vazifa berilganda avval docs/TZ.md ni o'qish, keyin kod o'zgartirish. Trigger: CyberShield, TZ, texnik vazifa, loyiha konteksti.
---

# CyberShield UZ konteksti

## Qachon ishlatiladi

- Foydalanuvchi "CyberShield", "TZ", "texnik vazifa" yoki "loyiha konteksti" deb yozganda yoki loyiha bo'yicha yangi xususiyat/handler so'raganda.

## Qadamlar

1. **Avval [docs/TZ.md](docs/TZ.md) ni o'qing** — loyiha maqsadi, modullar (APK, tuzoq havola, URL skanner), bot menyusi va xavfsizlik talablari.
2. Kod o'zgartirishda TZ ga muvofiqlikni saqlang: whitelist, activity.log, Admin faqat ADMIN_ID.
3. Bot buyruqlari (TZ bo'lim 5): `/start`, `/add_staff [ID]`, `/create_trap`, `/scan_apk`, `/scan_url`, `/stats`.

## Modullar qisqacha

- **APK tahlil:** Androguard, xavfli ruxsatlar (READ_SMS, READ_CONTACTS, RECORD_AUDIO, CAMERA), C2/Token/Chat ID regex.
- **Tuzoq havola:** Havola yaratish, Flask/FastAPI orqali IP/Geo/User-Agent yig'ish, bot orqali "Yangi firibgar tuzoqqa tushdi!" bildirishnoma.
- **Fishing skanner:** Whois, skrinshot, AI (GPT-4o/Llama) orqali Payme/Click/My.gov.uz o'xshashligi.

## Qoidalar

- [.cursor/rules/project.mdc](.cursor/rules/project.mdc), [python-bot.mdc](.cursor/rules/python-bot.mdc), [security-acl.mdc](.cursor/rules/security-acl.mdc) ga amal qiling.
