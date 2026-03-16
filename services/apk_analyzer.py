"""
CyberShield UZ — APK statik tahlil (Phase 2).
Sandbox: faqat berilgan fayl yo'lida ishlaydi, tashqariga chiqmaydi.
Androguard orqali: ruxsatnomalar, Bot Token, Chat ID, C2 URL lar.
"""
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Xavfli ruxsatnomalar (TZ 3.1)
DANGEROUS_PERMISSIONS = {
    "android.permission.READ_SMS",
    "android.permission.RECEIVE_SMS",
    "android.permission.READ_CONTACTS",
    "android.permission.RECORD_AUDIO",
    "android.permission.CAMERA",
}

# Telegram Bot Token regex (TZ): 9-10 raqam : 35 belgi
BOT_TOKEN_PATTERN = re.compile(r"\b([0-9]{9,10}:[A-Za-z0-9_-]{35})\b")
# Chat ID (raqamli, 5+ xona)
CHAT_ID_PATTERN = re.compile(r"\b(-?[0-9]{8,})\b")
# HTTP(S) URL
URL_PATTERN = re.compile(r"https?://[^\s\"'<>)\]]+", re.IGNORECASE)


@dataclass
class APKReport:
    """APK tahlil natijasi."""
    package: str = ""
    success: bool = False
    error: Optional[str] = None
    dangerous_permissions: list[str] = field(default_factory=list)
    all_permissions: list[str] = field(default_factory=list)
    bot_tokens: list[str] = field(default_factory=list)
    chat_ids: list[str] = field(default_factory=list)
    urls: list[str] = field(default_factory=list)


def _get_permissions(apk_obj) -> tuple[list[str], list[str]]:
    """APK dan barcha va xavfli ruxsatnomalarni olish."""
    try:
        all_perms = apk_obj.get_permissions() or []
    except Exception as e:
        logger.exception("APK get_permissions xato: %s", e)
        all_perms = []
    dangerous = [p for p in all_perms if p in DANGEROUS_PERMISSIONS]
    return all_perms, dangerous


def _string_value(s) -> str | None:
    """StringAnalysis / DEX string obyektidan matn olish (androguard 3 va 4)."""
    if s is None:
        return None
    for attr in ("value", "get_value"):
        if hasattr(s, attr):
            try:
                v = getattr(s, attr)
                if callable(v):
                    v = v()
                if isinstance(v, str) and v:
                    return v
                if v is not None:
                    return str(v).strip() or None
            except Exception:
                continue
    return str(s).strip() if str(s).strip() else None


def _get_all_dex_strings(d, dx) -> list[str]:
    """Barcha DEX fayllardan stringlarni yig'ish (androguard 3.x va 4.x)."""
    strings: list[str] = []
    # Androguard 4: stringlar asosan dx (Analysis) orqali
    if dx and hasattr(dx, "get_strings"):
        try:
            for s in dx.get_strings():
                val = _string_value(s)
                if val and isinstance(val, str):
                    strings.append(val)
        except Exception as e:
            logger.debug("dx.get_strings xato: %s", e)
    # Fallback: har bir DEX dan (androguard 3 yoki ba'zi 4 konfiguratsiyalar)
    if not strings and d:
        for dex in d:
            try:
                if hasattr(dex, "get_strings"):
                    for s in dex.get_strings():
                        val = _string_value(s)
                        if val and isinstance(val, str):
                            strings.append(val)
            except Exception as e:
                logger.debug("DEX get_strings xato: %s", e)
                continue
    return strings


def _search_strings(d, dx, pattern: re.Pattern) -> list[str]:
    """DEX stringlarida regex qidiruv."""
    found: set[str] = set()
    for val in _get_all_dex_strings(d, dx):
        for m in pattern.finditer(val):
            found.add(m.group(1) if m.lastindex else m.group(0))
    return list(found)


def _extract_c2_indicators(apk_obj, d, dx) -> tuple[list[str], list[str], list[str]]:
    """Bot token, Chat ID va URL larni DEX stringlaridan qidirish."""
    tokens = _search_strings(d, dx, BOT_TOKEN_PATTERN)
    urls = _search_strings(d, dx, URL_PATTERN)
    raw_ids = _search_strings(d, dx, CHAT_ID_PATTERN)
    chat_ids = [x for x in raw_ids if x.lstrip("-").isdigit() and len(x.lstrip("-")) >= 8][:20]
    return tokens[:10], chat_ids[:15], list(dict.fromkeys(urls))[:30]


def analyze_apk(apk_path: str | Path) -> APKReport:
    """
    APK faylni sandbox rejimida tahlil qilish.
    apk_path: faqat bitta fayl yo'li (temp katalogdan).
    """
    apk_path = Path(apk_path)
    if not apk_path.is_file() or apk_path.suffix.lower() != ".apk":
        return APKReport(success=False, error="Fayl .apk emas yoki mavjud emas.")

    report = APKReport()

    try:
        from androguard.misc import AnalyzeAPK
    except ImportError as e:
        logger.error("androguard import xato: %s", e)
        report.success = False
        report.error = "androguard o'rnatilmagan. pip install androguard"
        return report

    try:
        a, d, dx = AnalyzeAPK(str(apk_path))
    except Exception as e:
        logger.exception("APK ochilmadi: %s", apk_path)
        report.success = False
        report.error = f"APK ochilmadi: {e!s}"
        return report

    try:
        report.package = a.get_package() or "?"
        report.all_permissions, report.dangerous_permissions = _get_permissions(a)
        report.bot_tokens, report.chat_ids, report.urls = _extract_c2_indicators(a, d, dx)
        report.success = True
    except Exception as e:
        logger.exception("APK tahlil (package/perms/indicators) xato: %s", apk_path)
        report.success = False
        report.error = str(e)

    return report


def format_report(report: APKReport) -> str:
    """Tahlil hisobotini bot xabari uchun matn qilib qaytarish (xodim uchun hisobot)."""
    if not report.success:
        return f"❌ Tahlil xato: {report.error}"

    lines = [
        f"📦 Paket: `{report.package}`",
        "",
        "📋 Barcha ruxsatnomalar (%d ta):" % len(report.all_permissions),
    ]
    max_show = 15
    for p in report.all_permissions[:max_show]:
        short = p.split(".")[-1] if "." in p else p
        lines.append(f"  • {short}")
    if len(report.all_permissions) > max_show:
        lines.append(f"  … va yana {len(report.all_permissions) - max_show} ta")

    lines.append("")
    lines.append("⚠️ Xavfli ruxsatnomalar:")
    if report.dangerous_permissions:
        for p in report.dangerous_permissions:
            short = p.split(".")[-1] if "." in p else p
            lines.append(f"  • {short}")
    else:
        lines.append("  (aniqlanmadi)")

    lines.append("")
    lines.append("🤖 Bot Token / C2:")
    if report.bot_tokens:
        for t in report.bot_tokens[:5]:
            # Token ni to'liq ko'rsatmaslik (xavfsizlik)
            masked = t[:10] + "…" + t[-4:] if len(t) > 20 else "***"
            lines.append(f"  • `{masked}`")
    else:
        lines.append("  (aniqlanmadi)")

    if report.chat_ids:
        lines.append("  Chat ID lar: " + ", ".join(report.chat_ids[:5]))

    if report.urls:
        lines.append("")
        lines.append("🔗 URL lar (C2/Server):")
        for u in report.urls[:10]:
            lines.append(f"  • {u[:60]}{'…' if len(u) > 60 else ''}")

    return "\n".join(lines)
