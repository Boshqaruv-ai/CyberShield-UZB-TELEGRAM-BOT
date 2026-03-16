# Brauzerda kamera va mikrofon (ruxsat bilan) — bosqichma-bosqich

Foydalanuvchi **"Ruxsat beraman"** deb bosgandan keyin brauzerda kamera va mikrofon oqimini olish va serverga yuborish mumkin.

**Amalga oshirilgan:** Maxfiy suhbat ekranida "Video yoki ovozli xabar yuborish" bloki — tugma "Yozib yuborish" → ruxsat → preview + yozuv → "To'xtatish" → serverga `/api/trap_media_upload`. Kod: `trap_server/static/trap_landing.html`, `trap_server/app.py`.

---

## 1. Ruxsat so‘rash

Brauzerda kamera/mikrofon **yashirin** ochilmaydi. Avval foydalanuvchi ruxsat berishi kerak.

**Kod:**
```javascript
navigator.mediaDevices.getUserMedia({ video: true, audio: true })
  .then(function(stream) {
    // Ruxsat berildi — stream ishlatish mumkin
  })
  .catch(function(err) {
    // Rad etildi yoki xato
  });
```

- **video: true** — kamera
- **audio: true** — mikrofon  
Brauzer "Kamera va mikrofonga ruxsat bering" degan oyna chiqaradi. Foydalanuvchi "Ruxsat beraman" deb bosgachgina `stream` keladi.

---

## 2. Oqimni ekranda ko‘rsatish (preview)

Olingan `stream` ni `<video>` elementiga ulash:

```html
<video id="preview" autoplay playsinline muted></video>
```

```javascript
var video = document.getElementById("preview");
video.srcObject = stream;
```

`playsinline` — mobilda to‘liq ekranga otmasligi uchun. `muted` — ba’zi brauzerlar avtopley uchun ovozsiz talab qiladi.

---

## 3. Yozib olish (MediaRecorder)

Oqimdan audio/video yozib olish uchun **MediaRecorder** API:

```javascript
var recorder = new MediaRecorder(stream, { mimeType: "video/webm;codecs=vp9,opus" });
var chunks = [];

recorder.ondataavailable = function(e) {
  if (e.data.size > 0) chunks.push(e.data);
};
recorder.onstop = function() {
  var blob = new Blob(chunks, { type: "video/webm" });
  // blob ni serverga yuborish (4-qadam)
};
recorder.start(1000);  // har 1 soniyada chunk
setTimeout(function() { recorder.stop(); }, 15000);  // 15 soniya
```

- **start(1000)** — har 1 soniyada `ondataavailable` chaqiriladi.
- **stop()** — yozuv to‘xtatiladi, `onstop` da to‘liq `Blob` olish mumkin.

---

## 4. Serverga yuborish

Blob ni **FormData** orqali POST qilish:

```javascript
var formData = new FormData();
formData.append("video", blob, "record.webm");
formData.append("trap_id", trapId);

fetch("/api/trap_media_upload", {
  method: "POST",
  body: formData
}).then(function(r) { return r.json(); }).then(function(data) {
  console.log("Yuborildi", data);
});
```

Server (FastAPI/Flask) **multipart/form-data** qabul qiladi, faylni saqlaydi va kerak bo‘lsa owner ga Telegram orqali yuboradi.

---

## 5. Server qismi (qisqacha)

- **POST /api/trap_media_upload** — `trap_id` + fayl (video/audio).
- Faylni `DATA_DIR` yoki maxsus papkaga saqlash.
- Owner ga Telegram: "Tuzoqdan media yuborildi" + fayl yoki havola.

---

## 6. Muhim eslatmalar

| Narsa | Izoh |
|-------|------|
| **Ruxsat** | Kamera/mikrofon faqat foydalanuvchi "Ruxsat beraman" deb bosgach ishlaydi. Yashirin yoqish mumkin emas. |
| **HTTPS** | `getUserMedia` faqat **HTTPS** (yoki localhost) da ishlaydi. |
| **Permissions-Policy** | Agar sahifa javobida `Permissions-Policy: camera=(), microphone=()` bo‘lsa, brauzer ruxsat so‘ramaydi. Media ishlatish kerak bo‘lsa bu header ni kamera/mikrofon uchun olib tashlash kerak. |
| **Qonuniy** | Foydalanuvchidan aniq ruxsat olingan holda va qonun doirasida ishlatish mas’uliyat sizda. |

---

## 7. Loyihadagi joyi

Tuzoq sahifasida ixtiyoriy tugma: **"Video qo'ng'iroq"** yoki **"Ovozli xabar yuborish"**. Foydalanuvchi bosganda:

1. `getUserMedia({ video: true, audio: true })` chaqiladi.
2. Ruxsat berilsa — preview ko‘rsatiladi, 10–15 soniya MediaRecorder bilan yoziladi.
3. Yozuv tugagach Blob serverga POST qilinadi.
4. Owner Telegram da xabar (yoki fayl) oladi.

Batafsil: `trap_server/static/trap_landing.html` va `trap_server/app.py` da `/api/trap_media_upload` endpoint.
