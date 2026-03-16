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
from fastapi.responses import PlainTextResponse

from services.report_store import save_report

logger = logging.getLogger(__name__)

# trap_id: faqat hex belgilar, 1–32 ta (bot 12 ta yaratadi)
TRAP_ID_PATTERN = re.compile(r"^[a-fA-F0-9]{1,32}$")

DATA_DIR = Path(os.getenv("DATA_DIR", os.getenv("TRAP_DATA_DIR", "./data")))
BOT_TOKEN = os.getenv("BOT_TOKEN", os.getenv("API_TOKEN", ""))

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


def get_trap_owner(trap_id: str) -> int | None:
    """traps jadvalidan owner_id olish."""
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if not _db_path().exists():
            return None
        conn = sqlite3.connect(str(_db_path()))
        row = conn.execute("SELECT owner_id FROM traps WHERE trap_id = ?", (trap_id,)).fetchone()
        conn.close()
        return row[0] if row else None
    except Exception as e:
        logger.exception("get_trap_owner xato trap_id=%s: %s", trap_id, e)
        return None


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


@app.get("/{path_prefix}/{trap_id}", response_class=PlainTextResponse)
async def trap_hit(path_prefix: str, trap_id: str, request: Request):
    """Firibgar havolaga kirdi — ma'lumot yig'ish va bildirishnoma. path_prefix = TRAP_PATH (masalan meet, profile)."""
    if path_prefix != TRAP_PATH or not TRAP_ID_PATTERN.match(trap_id):
        logger.warning("trap_hit: noto'g'ri trap_id format: %s", trap_id[:50])
        return PlainTextResponse("Not Found", status_code=404)

    forwarded = request.headers.get("x-forwarded-for")
    ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "?")
    if not _check_trap_rate_limit(ip):
        return PlainTextResponse("Too Many Requests", status_code=429)

    owner_id = get_trap_owner(trap_id)
    if not owner_id:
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
    report_data = {"trap_id": trap_id, "ip": ip, "geo": geo, "user_agent": user_agent}
    try:
        save_report(DATA_DIR, "trap", report_data)
    except Exception as e:
        logger.exception("save_report trap xato: %s", e)

    log_trap_event(trap_id, detail)

    msg = (
        "Yangi firibgar tuzoqqa tushdi!\n\n"
        f"Trap: {trap_id}\n"
        f"IP: {ip}\n"
        f"Geo: {geo or '—'}\n"
        f"User-Agent: {user_agent[:200]}"
    )
    send_telegram(owner_id, msg)

    return PlainTextResponse("OK", status_code=200)
