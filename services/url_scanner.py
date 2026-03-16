"""
CyberShield UZ — URL/fishing tahlil (Phase 4).
Whois (domen sana, hosting), HTTP holat, skrinshot va AI brend o'xshashligi (TZ 3.3).
"""
import base64
import os
import re
import tempfile
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlparse

# Brendlar (TZ 3.3): Payme, Click, My.gov.uz
BRANDS = ("Payme", "Click", "My.gov.uz")

@dataclass
class URLReport:
    url: str = ""
    success: bool = False
    error: Optional[str] = None
    domain: str = ""
    whois_created: Optional[str] = None
    whois_registrar: Optional[str] = None
    whois_country: Optional[str] = None
    http_status: Optional[int] = None
    title: Optional[str] = None
    similarity_note: str = ""
    similarity_ai: str = ""  # AI (GPT-4o) brend o'xshashlik bahosi


def _extract_domain(url: str) -> str:
    try:
        parsed = urlparse(url if "://" in url else "https://" + url)
        return parsed.netloc or parsed.path.split("/")[0] or ""
    except Exception:
        return ""


def whois_lookup(domain: str) -> dict:
    """Domen uchun whois ma'lumotlari (creation date, registrar, country)."""
    out = {}
    try:
        import whois
        w = whois.whois(domain)
        if w.creation_date:
            out["created"] = str(w.creation_date[0]) if isinstance(w.creation_date, list) else str(w.creation_date)
        if w.registrar:
            out["registrar"] = str(w.registrar)
        if w.country:
            out["country"] = str(w.country)
    except Exception as e:
        out["error"] = str(e)
    return out


def fetch_page(url: str) -> tuple[Optional[int], Optional[str]]:
    """HTTP so'rov; status_code va title (tag dan) qaytaradi."""
    try:
        import requests
        r = requests.get(
            url if url.startswith("http") else "https://" + url,
            timeout=15,
            headers={"User-Agent": "CyberShield-UZ/1.0"},
            allow_redirects=True,
        )
        title = None
        if "text/html" in r.headers.get("content-type", ""):
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(r.text[:50000], "html.parser")
            t = soup.find("title")
            if t and t.string:
                title = t.string.strip()[:200]
        return r.status_code, title
    except Exception:
        return None, None


def _take_screenshot(url: str) -> Optional[bytes]:
    """Sayt skrinshoti (playwright). Playwright o'rnatilgan bo'lsa PNG bytes qaytaradi."""
    try:
        from playwright.sync_api import sync_playwright
        full_url = url if url.startswith("http") else "https://" + url
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page(viewport={"width": 1280, "height": 720})
                page.goto(full_url, wait_until="domcontentloaded", timeout=15000)
                page.wait_for_timeout(1500)
                raw = page.screenshot(type="png", full_page=False)
                return raw
            finally:
                browser.close()
    except Exception:
        return None


def _ai_similarity_openai(image_base64: str, api_key: str) -> str:
    """Skrinshot bo'yicha GPT-4o vision orqali Payme/Click/My.gov.uz ga o'xshashlik bahosi (o'zbekcha)."""
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        brands = ", ".join(BRANDS)
        resp = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                f"Ushbu veb-sahifa skrinshotini quyidagi O'zbekiston brendlariga "
                                f"o'xshashlik darajasi (0-100%) bo'yicha baholang: {brands}. "
                                "Fishing (soxta) sahifa bo'lishi mumkinligini hisobga oling. "
                                "Javobni qisqa va o'zbekcha bering, masalan: 'Payme ga o'xshashlik: 30%, Click: 10%. Xulosa: ...'"
                            ),
                        },
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_base64}"}},
                    ],
                }
            ],
            max_tokens=500,
        )
        if resp.choices and resp.choices[0].message.content:
            return resp.choices[0].message.content.strip()[:500]
    except Exception as e:
        return f"AI xato: {e!s}"
    return ""


def _ai_similarity_groq(url: str, domain: str, title: Optional[str], api_key: str) -> str:
    """URL, domen va sarlavha bo'yicha Groq (Llama) orqali brend o'xshashlik bahosi (o'zbekcha). Skrinshot yo'q."""
    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        brands = ", ".join(BRANDS)
        title_str = title or "—"
        prompt = (
            f"Quyidagi veb-sahifa ma'lumotlari berilgan:\n"
            f"URL: {url[:300]}\nDomen: {domain}\nSarlavha: {title_str}\n\n"
            f"Ushbu sahifa O'zbekiston brendlariga ({brands}) o'xshashlik darajasi (0-100%) bo'yicha baholang. "
            "Fishing (soxta) sahifa bo'lishi mumkinligini hisobga oling. "
            "Javobni qisqa va o'zbekcha bering, masalan: 'Payme ga o'xshashlik: 30%, Click: 10%. Xulosa: ...'"
        )
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
        )
        if resp.choices and resp.choices[0].message.content:
            return resp.choices[0].message.content.strip()[:500]
    except Exception as e:
        return f"AI xato: {e!s}"
    return ""


def scan_url(url: str) -> URLReport:
    """URL ni tahlil qilish: domen, whois, HTTP, title, skrinshot va AI brend o'xshashligi (TZ 3.3)."""
    report = URLReport(url=url)
    domain = _extract_domain(url)
    if not domain:
        report.error = "URL dan domen ajratib bo'lmadi."
        return report
    report.domain = domain

    whois_data = whois_lookup(domain)
    report.whois_created = whois_data.get("created")
    report.whois_registrar = whois_data.get("registrar")
    report.whois_country = whois_data.get("country")
    if whois_data.get("error"):
        report.similarity_note = f"Whois: {whois_data['error']}"

    status, title = fetch_page(url)
    report.http_status = status
    report.title = title

    # AI o'xshashlik: OPENAI (skrinshot + vision) yoki GROQ (matn asosida)
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if openai_key and url.startswith(("http://", "https://")):
        screenshot_bytes = _take_screenshot(url)
        if screenshot_bytes:
            b64 = base64.standard_b64encode(screenshot_bytes).decode("ascii")
            report.similarity_ai = _ai_similarity_openai(b64, openai_key) or "AI javob bo'sh."
        else:
            report.similarity_ai = "Skrinshot olinmadi (playwright o'rnatilgan bo'lishi kerak: pip install playwright && playwright install chromium)."
    elif groq_key:
        report.similarity_ai = _ai_similarity_groq(url, domain, report.title, groq_key) or "AI javob bo'sh."
    elif not openai_key and not groq_key:
        report.similarity_ai = "AI o'xshashlik: OPENAI_API_KEY yoki GROQ_API_KEY .env da sozlanmagan."

    report.success = True
    return report


def format_url_report(report: URLReport) -> str:
    """Hisobot matni (bot xabari uchun)."""
    if not report.success and report.error:
        return f"URL tahlil xato: {report.error}"

    lines = [
        f"URL: {report.url[:80]}{'…' if len(report.url) > 80 else ''}",
        f"Domen: {report.domain}",
        "",
        "Whois:",
        f"  Yaratilgan: {report.whois_created or '—'}",
        f"  Registrar: {report.whois_registrar or '—'}",
        f"  Mamlakat: {report.whois_country or '—'}",
        "",
        f"HTTP: {report.http_status or '—'}",
        f"Sarlavha: {(report.title or '—')[:100]}",
    ]
    if report.similarity_note:
        lines.append("")
        lines.append(report.similarity_note)
    if report.similarity_ai:
        lines.append("")
        lines.append("Brend o'xshashligi (AI):")
        lines.append(report.similarity_ai)
    return "\n".join(lines)
