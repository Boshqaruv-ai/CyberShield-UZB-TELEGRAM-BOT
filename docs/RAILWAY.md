# CyberShield UZ — Railway’da ishga tushirish

[Railway](https://railway.com/) da bot va tuzoq serverni bitta servis sifatida ishga tushirish mumkin. Public URL avtomatik beriladi — tuzoq havolasi ishlaydi va port (8080) ko‘rinmaydi.

---

## 0. Git orqali GitHub'ga push qilish

Loyiha papkasida (masalan `G:\CyberShield UZ`) terminal oching. Repo allaqachon bo'sh yaratilgan bo'lsa (**push an existing repository**):

```bash
git init
git add .
git commit -m "feat: CyberShield UZ — bot, tuzoq, URL skanner, WebApp"
git branch -M main
git remote add origin https://github.com/nurmurodovdamirjon-debug/CyberShield-UZ.git
git push -u origin main
```

**.gitignore** tufayli `.env`, `activity.log`, `users.db`, `data/`, `venv/` va boshqa maxfiy/keraksiz fayllar push qilinmaydi. Railway da **Variables** orqali `API_TOKEN`, `ADMIN_ID` va boshqalarni kiritasiz.

Agar repo allaqachon `git init` qilingan va boshqa remote bor bo'lsa:

```bash
git remote add origin https://github.com/nurmurodovdamirjon-debug/CyberShield-UZ.git
git branch -M main
git push -u origin main
```

---

## 1. Tayyorgarlik

- GitHub (yoki GitLab) da reponingiz bo‘lishi kerak.
- Railway akkaunti: [railway.com](https://railway.com/) → Sign up / Login.

---

## 2. Loyihani Railway’ga ulash

1. **New Project** → **Deploy from GitHub repo**.
2. Reponi tanlang (CyberShield UZ).
3. **Add variables** (yoki keyin **Variables** bo‘limida):
   - `API_TOKEN` — BotFather tokeni
   - `ADMIN_ID` — Telegram user ID (raqam)
   - `DATA_DIR` — `/app/data` (ma’lumotlar volume uchun)
   - `TRAP_BASE_URL` — **boshqa qatorga yozmang**; avtomatik public URL ni keyin qo‘shamiz
   - `WEBAPP_BASE_URL` — WebApp va APK yuklash uchun; deploy dan keyin `https://tanishuvga-kirish-uz.up.railway.app` qo‘ying
   - `TRAP_PATH` — `meet` (ixtiyoriy, tanishuv-style havola)
   - `GROQ_API_KEY` yoki `OPENAI_API_KEY` — URL skanner AI uchun (ixtiyoriy)

---

## 3. Volume (ma’lumotlar saqlash)

1. Servisni tanlang → **Variables** yonida **Volumes**.
2. **Add Volume** → mount path: `/app/data`.
3. Bu papkada `users.db`, `activity.log` va boshqa ma’lumotlar saqlanadi.

---

## 4. Start command (bot + tuzoq birga)

1. Servis → **Settings** → **Deploy**.
2. **Custom Start Command** maydoniga yozing:
   ```bash
   ./scripts/start_railway.sh
   ```
3. Saqlang. Bu buyruq tuzoq serverni `PORT` da ishga tushiradi va botni asosiy process qiladi.

---

## 5. TRAP_BASE_URL ni public URL ga qo‘yish

1. Deploy tugagach, **Settings** → **Networking** → **Generate Domain** (yoki **Public Networking**).
2. Berilgan manzilni nusxalang (tuzoq va ishonch uchun domen: `https://tanishuvga-kirish-uz.up.railway.app`).
3. **Variables** ga qo‘shing:
   - `TRAP_BASE_URL` = `https://tanishuvga-kirish-uz.up.railway.app`
   - `WEBAPP_BASE_URL` = `https://tanishuvga-kirish-uz.up.railway.app` (WebApp hisobotlar va `/upload_apk` uchun)
4. **Redeploy** qiling (Variables o‘zgargach deploy qayta ishga tushadi).

Shundan keyin `/create_trap` havolasi shunga o‘xshash bo‘ladi:  
`https://tanishuvga-kirish-uz.up.railway.app/meet/xxxxx` — port yo‘q, istalgan qurilma dan ochiladi.

**Muhim:** Tuzoq havolasi uchun ishonchli domen — `tanishuvga-kirish-uz.up.railway.app` (Settings → Networking da shu domen ko‘rsatiladi). Agar boshqa domen (masalan `tanishuv.uz`) ishlatmoqchi bo‘lsangiz, `TRAP_BASE_URL=https://tanishuv.uz` qo‘yishingiz mumkin — lekin **o‘sha domen Railway loyihangizga (Custom Domain) ulangan bo‘lishi kerak**. Aks holda tuzoq ishlamaydi. Javob kelmasa, TRAP_BASE_URL ni `https://tanishuvga-kirish-uz.up.railway.app` qilib qo‘ying.

**Bot faqat bitta instance:** Bir xil `API_TOKEN` bilan mahalliy kompyuterdagi bot va Railway dagi botni bir vaqtda ishga tushirsangiz, logda `TelegramConflictError` chiqadi. Railway da deploy qilgan bo‘lsangiz, mahalliy botni to‘xtating (yoki aksincha).

---

## 6. Tekshirish

- Botda `/start` — kirish ishlashi kerak.
- `/create_trap` — havola `https://...railway.app/meet/xxx` ko‘rinishi kerak.
- Havolani brauzerda oching — bir necha soniyadan keyin Telegram’da "Yangi firibgar tuzoqqa tushdi!" xabari kelishi kerak.

---

## 7. WebApp (ixtiyoriy)

Agar hisobotlar WebApp’ni ham Railway’da ochmoqchi bo‘lsangiz, **ikkinchi servis** qo‘shing:

- **New Service** → **GitHub Repo** (yoki bir xil repo).
- **Root Directory** bir xil, **Start Command**: `python webapp_server.py`
- **Variables**: `WEBAPP_DATA_DIR=/app/data`, `PORT=5000`
- **Volume** qo‘shing: `/app/data` (bot/trap bilan bir xil loyihada bo‘lsa, volume’larni alohida saqlash kerak — Railway’da servislar volume’larni bo‘lishmaydi, shuning uchun WebApp uchun alohida servisda ma’lumotlar syncing murakkab; oddiy variant — faqat bot+tuzoq bir servisda, WebApp ni keyinroq qo‘shish).

Hozircha faqat bot + tuzoqni bir servisda ishga tushirish kifoya.

---

## 8. Xulosa

| Narsa            | Qayerda                    |
|------------------|----------------------------|
| Bot + tuzoq      | Bir servis, `start_railway.sh` |
| Public URL       | TRAP_BASE_URL = Railway domen |
| Ma’lumotlar      | Volume `/app/data`         |
| Tuzoq havola     | `https://...railway.app/meet/xxx` |

Savollar bo‘lsa: [Railway Docs](https://docs.railway.app/).
