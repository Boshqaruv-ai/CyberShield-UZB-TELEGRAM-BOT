---
name: security-audit
description: CyberShield UZ uchun xavfsizlik tekshiruvi — token/parol kodda yo'qligi, SQL injection, input validation, activity.log, dependency audit. Trigger: xavfsizlik tekshiruvi, audit, secret, dependency.
---

# Xavfsizlik tekshiruvi

## Qachon ishlatiladi

- Foydalanuvchi "xavfsizlik tekshiruvi", "audit", "secret" yoki "dependency" deb yozganda yoki kod review so'raganda.

## Tekshiruv ro'yxati

1. **Maxfiy ma'lumotlar:** Kod ichida `API_TOKEN`, `ADMIN_ID`, parol yoki boshqa secretlar bo'lmasin; faqat `os.getenv()` yoki `.env`.
2. **SQL:** Parametrli so'rovlar ishlatilganini tekshiring; string concatenation orqali SQL yozilmasin.
3. **Input:** Foydalanuvchi kiritgan URL va matnlar sanitizatsiya qilinsin (tuzoq backend va bot input).
4. **Activity log:** Xodim harakati (buyruq, tekshirilgan fayl) `activity.log` ga yoziladiganini tekshiring.
5. **Dependency:** `pip audit` yoki `scripts/audit.ps1` ishlatib zafiyatlarni tekshiring.

## Skript

- Tezkor tekshiruv: `scripts/audit.ps1` (agar mavjud bo'lsa) — `pip audit` va repo ichida secret qidirish.

## Qoidalar

- [security-acl.mdc](.cursor/rules/security-acl.mdc) va [python-bot.mdc](.cursor/rules/python-bot.mdc) dagi talablar bajarilganini tasdiqlang.
