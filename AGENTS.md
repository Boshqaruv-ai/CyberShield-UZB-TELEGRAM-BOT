# CyberShield UZ — Agent konfiguratsiyalari

Vazifa turi bo'yicha agentlar va ularning qamrovi. Qoidalar: `.cursor/rules/project.mdc`, `python-bot.mdc`, `security-acl.mdc`.

---

## Bot agent

**Vazifa:** Telegram bot (Aiogram), yangi handler/menyu, staff/ACL mantiqi.

**Qamrov:**
- `bot.py`, `handlers/`, `db/` (yoki ekvivalent)
- TZ bo'lim 5 — bot buyruqlari: `/start`, `/add_staff [ID]`, `/create_trap`, `/scan_apk`, `/scan_url`, `/stats`

**Qoidalar:** project.mdc, python-bot.mdc, security-acl.mdc. Kirish faqat whitelist, harakatlar activity.log ga.

---

## Trap-server agent

**Vazifa:** Tuzoq havola backend (Flask yoki FastAPI), IP/Geo/User-Agent yig'ish, botga bildirishnoma yuborish.

**Qamrov:**
- `trap_server/` yoki `web/` (tuzoq backend kodi)
- TZ 3.2 — honey-link, IP trapping, "Yangi firibgar tuzoqqa tushdi!" bildirishnoma

**Qoidalar:** project.mdc, python-bot.mdc, security-acl.mdc. Input sanitizatsiya, kerak bo'lsa rate limit.

---

## Security agent

**Vazifa:** Kod va konfiguratsiya review, secret/dependency tekshiruvi, ACL va logging tekshiruvi.

**Qamrov:**
- Butun repo
- Skill: `.cursor/skills/security-audit/`
- Command: `scripts/audit.ps1`

**Qoidalar:** security-acl.mdc, python-bot.mdc. Token kodda yo'qligi, parametrli SQL, activity.log.

---

## Docs agent

**Vazifa:** Docstring, README, `docs/TZ.md` yangilash, foydalanuvchi yo'riqnomasi.

**Qamrov:**
- `docs/`, barcha modullar (bot, trap, APK, URL skanner)

**Qoidalar:** project.mdc. Til: o'zbek (foydalanuvchi matnlari), kod izohlari loyiha konvensiyasiga muvofiqlikda.
