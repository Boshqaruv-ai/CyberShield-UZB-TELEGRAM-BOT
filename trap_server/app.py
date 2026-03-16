"""
CyberShield UZ — tuzoq havola backend.
GET /t/<trap_id>: IP, Geo, User-Agent yig'adi va owner ga Telegram orqali xabar yuboradi.
IP bo'yicha rate limit: daqiqada N ta so'rov (DDoS himoya).
"""
import logging
import os
import re
import sqlite3
import time
from collections import defaultdict
from pathlib import Path

import requests
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, JSONResponse
from pydantic import BaseModel

from services.report_store import save_report

logger = logging.getLogger(__name__)

# trap_id: faqat hex belgilar, 1–32 ta (bot 12 ta yaratadi)
TRAP_ID_PATTERN = re.compile(r"^[a-fA-F0-9]{1,32}$")
# slug: qiziqarli havola (masalan sovga-42, tanishuv-777)
SLUG_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{2,40}$")

DATA_DIR = Path(os.getenv("DATA_DIR", os.getenv("TRAP_DATA_DIR", "./data")))
BOT_TOKEN = os.getenv("BOT_TOKEN", os.getenv("API_TOKEN", ""))

# Tuzoq asosiy URL — xabar va alohida link forvard qilish uchun
TRAP_BASE_URL = (os.getenv("TRAP_BASE_URL", "") or "").rstrip("/")
# Havola yo'li: /t/ o'rniga /meet/, /profile/ (tanishuv sayti va h.k.)
TRAP_PATH = (os.getenv("TRAP_PATH", "t") or "t").strip().strip("/") or "t"
if not re.match(r"^[a-zA-Z0-9_-]+$", TRAP_PATH):
    TRAP_PATH = "t"

# Rate limit: IP uchun daqiqada maksimal kirishlar
TRAP_RATE_LIMIT_PER_MIN = int(os.getenv("TRAP_RATE_LIMIT_PER_MIN", "20"))
TRAP_RATE_WINDOW = int(os.getenv("TRAP_RATE_LIMIT_WINDOW", "60"))

_trap_hits: dict[str, list[float]] = defaultdict(list)


def _check_trap_rate_limit(ip: str) -> bool:
    """True = ruxsat, False = limit oshdi."""
    now = time.time()
    cutoff = now - TRAP_RATE_WINDOW
    _trap_hits[ip] = [t for t in _trap_hits[ip] if t > cutoff]
    if len(_trap_hits[ip]) >= TRAP_RATE_LIMIT_PER_MIN:
        return False
    _trap_hits[ip].append(now)
    return True


app = FastAPI(title="CyberShield Trap")


def _db_path():
    return DATA_DIR / "users.db"


def get_trap_row(identifier: str) -> tuple[int | None, str | None]:
    """traps jadvalidan identifier (trap_id yoki slug) bo'yicha owner_id va trap_id olish. (owner_id, trap_id) yoki (None, None)."""
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if not _db_path().exists():
            return None, None
        conn = sqlite3.connect(str(_db_path()))
        row = conn.execute(
            "SELECT owner_id, trap_id FROM traps WHERE trap_id = ? OR slug = ?",
            (identifier, identifier),
        ).fetchone()
        conn.close()
        return (row[0], row[1]) if row else (None, None)
    except Exception as e:
        logger.exception("get_trap_row xato identifier=%s: %s", identifier, e)
        return None, None


def log_trap_event(trap_id: str, detail: str):
    """events jadvaliga trap_hit yozish."""
    try:
        if not _db_path().exists():
            return
        from datetime import datetime
        conn = sqlite3.connect(str(_db_path()))
        conn.execute(
            "INSERT INTO events (type, user_id, detail, created_at) VALUES (?, ?, ?, ?)",
            ("trap_hit", 0, f"{trap_id}:{detail}", datetime.utcnow().isoformat() + "Z"),
        )
        conn.commit()
        conn.close()
    except Exception as e:
        logger.exception("log_trap_event xato trap_id=%s: %s", trap_id, e)


def send_telegram(chat_id: int, text: str) -> bool:
    if not BOT_TOKEN:
        logger.warning("send_telegram: BOT_TOKEN yo'q")
        return False
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={"chat_id": chat_id, "text": text, "disable_web_page_preview": True},
            timeout=10,
        )
        if r.status_code != 200:
            logger.error("Telegram sendMessage chat_id=%s status=%s: %s", chat_id, r.status_code, r.text[:200])
        return r.status_code == 200
    except Exception as e:
        logger.exception("send_telegram xato chat_id=%s: %s", chat_id, e)
        return False


def _valid_trap_identifier(identifier: str) -> bool:
    """Path segment trap_id (hex) yoki slug bo'lsa True."""
    return bool(TRAP_ID_PATTERN.match(identifier) or SLUG_PATTERN.match(identifier))


def _trap_landing_html(trap_id: str) -> str:
    """Firibgar uchun sohta sahifa — static/trap_landing.html yoki o'rnatilgan HTML. trap_id inject qilinadi."""
    static_file = Path(__file__).resolve().parent / "static" / "trap_landing.html"
    if static_file.is_file():
        try:
            html = static_file.read_text(encoding="utf-8")
            return html.replace("{{TRAP_ID}}", trap_id).replace("{{TRAP_PATH}}", TRAP_PATH)
        except Exception as e:
            logger.warning("trap_landing.html o'qilmadi: %s", e)
    fallback_html = """<!DOCTYPE html>
<html lang="uz">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Tanishuvga kirish...</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600&display=swap" rel="stylesheet">
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Outfit', -apple-system, sans-serif;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
      color: #e2e8f0;
      padding: 1rem;
    }
    .card {
      max-width: 420px;
      width: 100%;
      background: rgba(30, 41, 59, 0.85);
      border: 1px solid rgba(148, 163, 184, 0.2);
      border-radius: 20px;
      padding: 2.5rem;
      text-align: center;
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.4);
    }
    .avatar {
      width: 72px;
      height: 72px;
      margin: 0 auto 1.5rem;
      background: linear-gradient(145deg, #3b82f6, #2563eb);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 2rem;
      animation: pulse 2s ease-in-out infinite;
    }
    @keyframes pulse { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.85; transform: scale(1.02); } }
    .spinner {
      width: 48px;
      height: 48px;
      margin: 1.25rem auto;
      border: 3px solid rgba(59, 130, 246, 0.2);
      border-top-color: #3b82f6;
      border-radius: 50%;
      animation: spin 0.9s linear infinite;
    }
    @keyframes spin { to { transform: rotate(360deg); } }
    h1 {
      font-size: 1.35rem;
      font-weight: 600;
      margin-bottom: 0.5rem;
      letter-spacing: -0.02em;
    }
    p {
      color: #94a3b8;
      font-size: 0.95rem;
      line-height: 1.5;
    }
    .bar {
      height: 4px;
      background: rgba(59, 130, 246, 0.2);
      border-radius: 2px;
      margin-top: 1.75rem;
      overflow: hidden;
    }
    .bar-fill {
      height: 100%;
      width: 35%;
      background: linear-gradient(90deg, #3b82f6, #60a5fa);
      border-radius: 2px;
      animation: load 2s ease-in-out infinite;
    }
    @keyframes load { 0% { width: 20%; } 50% { width: 70%; } 100% { width: 20%; } }
  </style>
</head>
<body>
  <div class="card">
    <div class="avatar">👋</div>
    <h1>Tanishuvga kirish</h1>
    <p>Tanishuv sessiyasi yuklanmoqda, biroz kuting...</p>
    <div class="spinner"></div>
    <div class="bar"><div class="bar-fill"></div></div>
  </div>
  <script>window.__TRAP_ID__ = "{{TRAP_ID}}"; window.__TRAP_PATH__ = "{{TRAP_PATH}}";</script>
</body>
</html>"""
    return fallback_html.replace("{{TRAP_ID}}", trap_id).replace("{{TRAP_PATH}}", TRAP_PATH)


@app.get("/{path_prefix}/{trap_id}", response_class=HTMLResponse)
async def trap_hit(path_prefix: str, trap_id: str, request: Request):
    """Firibgar havolaga kirdi — ma'lumot yig'ish va bildirishnoma. Havola vaqtincha emas: har bir kishi bosganda (firibgar boshqaga yuborgan bo'lsa ham) yangi IP/Geo yig'iladi va owner ga xabar ketadi."""
    if path_prefix != TRAP_PATH or not _valid_trap_identifier(trap_id):
        logger.warning("trap_hit: noto'g'ri path: %s / %s", path_prefix, trap_id[:50])
        return PlainTextResponse("Not Found", status_code=404)

    forwarded = request.headers.get("x-forwarded-for")
    ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "?")
    if not _check_trap_rate_limit(ip):
        return PlainTextResponse("Too Many Requests", status_code=429)

    owner_id, resolved_trap_id = get_trap_row(trap_id)
    if not owner_id or not resolved_trap_id:
        return PlainTextResponse("Not Found", status_code=404)
    user_agent = request.headers.get("user-agent", "")

    geo = ""
    try:
        if ip and ip != "?" and not ip.startswith("127."):
            r = requests.get(f"http://ip-api.com/json/{ip}?fields=country,city,isp", timeout=3)
            if r.status_code == 200:
                d = r.json()
                if d.get("country"):
                    geo = f"{d.get('country', '')}, {d.get('city', '')}, {d.get('isp', '')}"
    except Exception as e:
        logger.warning("Geo so'rov xato ip=%s: %s", ip, e)

    detail = f"IP={ip} | Geo={geo} | UA={user_agent[:80]}"
    report_data = {"trap_id": resolved_trap_id, "ip": ip, "geo": geo, "user_agent": user_agent}
    try:
        save_report(DATA_DIR, "trap", report_data)
    except Exception as e:
        logger.exception("save_report trap xato: %s", e)

    log_trap_event(resolved_trap_id, detail)

    trap_link = f"{TRAP_BASE_URL}/{TRAP_PATH}/{trap_id}" if TRAP_BASE_URL else ""
    msg = (
        "Yangi firibgar tuzoqqa tushdi!\n\n"
        f"Trap: {resolved_trap_id}\n"
        f"IP: {ip}\n"
        f"Geo: {geo or '—'}\n"
        f"User-Agent: {user_agent[:200]}"
    )
    if trap_link:
        msg += f"\n\n🔗 Havola:\n{trap_link}"
    send_telegram(owner_id, msg)
    # Alohida xabar — faqat link (oson forward qilish uchun)
    if trap_link:
        send_telegram(owner_id, f"🔗 Tuzoq havolasi (forward qilish uchun):\n{trap_link}")

    return HTMLResponse(_trap_landing_html(trap_id), status_code=200)


class TrapCollectBody(BaseModel):
    trap_id: str
    screen: str | None = None
    referrer: str | None = None
    time_on_page_sec: float | None = None
    form_data: dict | None = None


@app.post("/api/trap_collect")
async def api_trap_collect(request: Request, body: TrapCollectBody):
    """Sohta sahifadan yig'ilgan ma'lumotlar (ekran, referrer, forma). Owner ga Telegram orqali yuboriladi."""
    forwarded = request.headers.get("x-forwarded-for")
    ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "?")
    if not _check_trap_rate_limit(ip):
        return JSONResponse({"ok": False, "error": "limit"}, status_code=429)
    if not _valid_trap_identifier(body.trap_id):
        return JSONResponse({"ok": False, "error": "invalid_trap"}, status_code=400)
    owner_id, resolved_trap_id = get_trap_row(body.trap_id)
    if not owner_id or not resolved_trap_id:
        return JSONResponse({"ok": False, "error": "not_found"}, status_code=404)

    if body.form_data and any(body.form_data.values()):
        parts = ["✅ Firibgar ro'yxatdan o'tdi (forma to'ldirdi):\n", f"Trap: {resolved_trap_id}", f"IP: {ip}"]
    else:
        parts = ["📋 Tuzoqda qo'shimcha ma'lumot:\n", f"Trap: {resolved_trap_id}", f"IP: {ip}"]
    if body.screen:
        parts.append(f"Ekran: {body.screen}")
    if body.referrer:
        parts.append(f"Referrer: {body.referrer[:200]}")
    if body.time_on_page_sec is not None:
        parts.append(f"Sahifada vaqt: {int(body.time_on_page_sec)} s")
    if body.form_data:
        for k, v in (body.form_data or {}).items():
            if v:
                parts.append(f"{k}: {str(v)[:150]}")
    msg = "\n".join(parts)
    send_telegram(owner_id, msg)

    report_data = {"trap_id": resolved_trap_id, "ip": ip, "screen": body.screen, "referrer": body.referrer}
    if body.form_data:
        report_data["form_data"] = body.form_data
    if body.time_on_page_sec is not None:
        report_data["time_on_page_sec"] = body.time_on_page_sec
    try:
        save_report(DATA_DIR, "trap", report_data)
    except Exception as e:
        logger.exception("save_report trap collect: %s", e)
    return JSONResponse({"ok": True})
