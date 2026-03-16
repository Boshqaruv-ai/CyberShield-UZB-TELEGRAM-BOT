"""
Unit testlar: services.apk_analyzer — regex, format_report, analyze_apk (fayl tekshiruvi).
"""
import pytest
from pathlib import Path

from services.apk_analyzer import (
    BOT_TOKEN_PATTERN,
    CHAT_ID_PATTERN,
    URL_PATTERN,
    DANGEROUS_PERMISSIONS,
    APKReport,
    format_report,
    analyze_apk,
)


class TestRegexPatterns:
    """Bot Token, Chat ID va URL regexlarini tekshirish."""

    def test_bot_token_pattern_valid(self):
        # TZ: 9-10 raqam : 35 belgi (A-Za-z0-9_-)
        s = "123456789:AAHdqTcvCH1vGWJxfSeofSAsHbK8P7g5b12"
        m = BOT_TOKEN_PATTERN.search(s)
        assert m is not None
        assert m.group(1) == s

    def test_bot_token_pattern_9_digits(self):
        s = "123456789:AAHdqTcvCH1vGWJxfSeofSAsHbK8P7g5b12"  # 9 raqam + 35 belgi
        assert BOT_TOKEN_PATTERN.search(s) is not None

    def test_bot_token_pattern_invalid_short(self):
        s = "12345678:AAHdqTcvCH1vGWJxfSeofSAsHbK8P7g5b"  # 8 raqam
        assert BOT_TOKEN_PATTERN.search(s) is None

    def test_chat_id_pattern_positive(self):
        s = "123456789"
        m = CHAT_ID_PATTERN.search(s)
        assert m is not None

    def test_chat_id_pattern_negative(self):
        s = "-100123456789"
        m = CHAT_ID_PATTERN.search(s)
        assert m is not None

    def test_url_pattern_https(self):
        s = "https://api.telegram.org/bot"
        m = URL_PATTERN.search(s)
        assert m is not None

    def test_url_pattern_http(self):
        s = "http://evil.com/c2"
        m = URL_PATTERN.search(s)
        assert m is not None


class TestFormatReport:
    """format_report() chiqishini tekshirish."""

    def test_format_report_error(self):
        r = APKReport(success=False, error="Fayl .apk emas.")
        out = format_report(r)
        assert "xato" in out.lower() or "error" in out.lower()
        assert "Fayl .apk emas" in out

    def test_format_report_success_no_danger(self):
        r = APKReport(
            success=True,
            package="com.example.app",
            dangerous_permissions=[],
            bot_tokens=[],
            chat_ids=[],
            urls=[],
        )
        out = format_report(r)
        assert "com.example.app" in out
        assert "aniqlanmadi" in out or "Bot Token" in out

    def test_format_report_with_dangerous_permissions(self):
        r = APKReport(
            success=True,
            package="com.malware",
            dangerous_permissions=["android.permission.READ_SMS", "android.permission.CAMERA"],
            bot_tokens=["123456789:AAHxxx"],
            chat_ids=["123456789"],
            urls=["https://c2.evil.com"],
        )
        out = format_report(r)
        assert "READ_SMS" in out or "SMS" in out
        assert "CAMERA" in out
        assert "***" in out or "…" in out  # token masked
        assert "https://c2.evil.com" in out or "c2.evil" in out


class TestAnalyzeApk:
    """analyze_apk() fayl mavjudligi va kengaytmasi."""

    def test_analyze_apk_nonexistent(self, tmp_path: Path):
        p = tmp_path / "nonexistent.apk"
        report = analyze_apk(p)
        assert report.success is False
        assert report.error is not None

    def test_analyze_apk_wrong_extension(self, tmp_path: Path):
        p = tmp_path / "file.txt"
        p.write_text("not an apk")
        report = analyze_apk(p)
        assert report.success is False
        assert ".apk" in (report.error or "").lower() or "emas" in (report.error or "")
