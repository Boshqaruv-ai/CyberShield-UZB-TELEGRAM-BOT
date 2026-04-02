"""
Unit testlar: services.url_scanner — domen ajratish, whois, HTTP, format_report.
"""
import os
from unittest.mock import MagicMock, patch

import pytest

from services.url_scanner import (
    URLReport,
    _extract_domain,
    whois_lookup,
    fetch_page,
    scan_url,
    format_url_report,
)


class TestExtractDomain:
    """_extract_domain() funksiyasini tekshirish."""

    def test_https_url(self):
        url = "https://example.com/path?query=1"
        assert _extract_domain(url) == "example.com"

    def test_http_url(self):
        url = "http://test.org/page"
        assert _extract_domain(url) == "test.org"

    def test_url_without_scheme(self):
        url = "evil.com/phishing"
        assert _extract_domain(url) == "evil.com"

    def test_url_with_port(self):
        url = "https://payme.uz:8080/login"
        assert _extract_domain(url) == "payme.uz:8080"

    def test_invalid_url(self):
        url = "not-a-valid-url"
        domain = _extract_domain(url)
        assert domain == "not-a-valid-url"

    def test_empty_url(self):
        assert _extract_domain("") == ""


class TestWhoisLookup:
    """whois_lookup() funksiyasini tekshirish (mock orqali)."""

    def test_whois_success(self):
        """whois modulli muvaffaqiyatli qaytarish."""
        mock_whois = MagicMock()
        mock_whois.creation_date = ["2020-01-15"]
        mock_whois.registrar = "Some Registrar"
        mock_whois.country = "UZ"

        with patch("whois.whois", return_value=mock_whois):
            result = whois_lookup("example.uz")
            assert result.get("created") == "2020-01-15"
            assert result.get("registrar") == "Some Registrar"
            assert result.get("country") == "UZ"

    def test_whois_no_data(self):
        """whois bo'sh ma'lumot qaytarsa."""
        mock_whois = MagicMock()
        mock_whois.creation_date = None
        mock_whois.registrar = None
        mock_whois.country = None

        with patch("whois.whois", return_value=mock_whois):
            result = whois_lookup("empty.uz")
            assert "created" not in result
            assert "registrar" not in result
            assert "country" not in result

    def test_whois_exception(self):
        """whois exception yuzaga kelsa."""
        with patch("whois.whois", side_effect=Exception("Domain not found")):
            result = whois_lookup("nonexistent.invalid")
            assert "error" in result
            assert "Domain not found" in result.get("error", "")


class TestFetchPage:
    """fetch_page() — HTTP so'rov va title ajratish."""

    def test_fetch_page_success(self):
        """HTTP 200 va title bilan."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"content-type": "text/html"}
        mock_response.text = "<html><head><title>Test Page</title></head><body></body></html>"
        mock_response.raise_for_status = MagicMock()

        with patch("requests.get", return_value=mock_response):
            status, title = fetch_page("https://example.com")
            assert status == 200
            assert title == "Test Page"

    def test_fetch_page_non_html(self):
        """HTML bo'lmagan content."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.headers = {"content-type": "application/json"}
        mock_response.text = '{"status": "ok"}'

        with patch("requests.get", return_value=mock_response):
            status, title = fetch_page("https://api.example.com")
            assert status == 200
            assert title is None

    def test_fetch_page_exception(self):
        """Network xatolik."""
        with patch("requests.get", side_effect=Exception("Connection error")):
            status, title = fetch_page("https://unreachable.com")
            assert status is None
            assert title is None


class TestScanUrl:
    """scan_url() — to'liq URL tahlil (mock orqali)."""

    def test_scan_url_success(self):
        """Muvaffaqiyatli URL tahlil."""
        with patch("services.url_scanner._extract_domain", return_value="example.com"):
            with patch("services.url_scanner.whois_lookup", return_value={"created": "2021-05-10"}):
                with patch("services.url_scanner.fetch_page", return_value=(200, "Example")):
                    with patch.dict(os.environ, {"OPENAI_API_KEY": "", "GROQ_API_KEY": ""}):
                        report = scan_url("https://example.com")
                        assert report.success is True
                        assert report.domain == "example.com"
                        assert report.whois_created == "2021-05-10"
                        assert report.http_status == 200
                        assert report.title == "Example"

    def test_scan_url_invalid_domain(self):
        """Domen ajratib bo'lmadi."""
        with patch("services.url_scanner._extract_domain", return_value=""):
            report = scan_url("not-a-url")
            assert report.success is False
            assert report.error is not None
            assert "domen" in report.error.lower()

    def test_scan_url_with_ai_groq(self):
        """GROQ API key bo'lsa AI o'xshashlik."""
        groq_response = MagicMock()
        groq_response.choices = [MagicMock(message=MagicMock(content="Payme ga o'xshashlik: 20%"))]

        with patch("services.url_scanner._extract_domain", return_value="payme.uz"):
            with patch("services.url_scanner.whois_lookup", return_value={}):
                with patch("services.url_scanner.fetch_page", return_value=(200, "Payme Clone")):
                    with patch("groq.Groq") as mock_groq:
                        mock_client = MagicMock()
                        mock_groq.return_value = mock_client
                        mock_client.chat.completions.create.return_value = groq_response

                        with patch.dict(os.environ, {"OPENAI_API_KEY": "", "GROQ_API_KEY": "test-key"}):
                            report = scan_url("https://payme.uz")
                            assert report.success is True
                            assert "Payme" in report.similarity_ai

    def test_scan_url_no_api_keys(self):
        """API keylar yo'q bo'lsa, AI o'xshashlik xabar beradi."""
        with patch("services.url_scanner._extract_domain", return_value="test.com"):
            with patch("services.url_scanner.whois_lookup", return_value={}):
                with patch("services.url_scanner.fetch_page", return_value=(200, "Test")):
                    with patch.dict(os.environ, {"OPENAI_API_KEY": "", "GROQ_API_KEY": ""}):
                        report = scan_url("https://test.com")
                        assert report.success is True
                        assert "API_KEY" in report.similarity_ai or "o'xshashlik" in report.similarity_ai.lower()


class TestFormatUrlReport:
    """format_url_report() — hisobot matni."""

    def test_format_report_error(self):
        """Xatolik holati."""
        report = URLReport(url="https://bad.com", success=False, error="Domen topilmadi")
        out = format_url_report(report)
        assert "xato" in out.lower() or "error" in out.lower()
        assert "Domen topilmadi" in out

    def test_format_report_success_basic(self):
        """Muvaffaqiyatli basic hisobot."""
        report = URLReport(
            url="https://example.com",
            success=True,
            domain="example.com",
            whois_created="2020-01-01",
            whois_registrar="Example Registrar",
            whois_country="UZ",
            http_status=200,
            title="Example Site",
        )
        out = format_url_report(report)
        assert "example.com" in out
        assert "2020-01-01" in out
        assert "Example Registrar" in out
        assert "200" in out
        assert "Example Site" in out

    def test_format_report_with_ai_similarity(self):
        """AI o'xshashlik bilan hisobot."""
        report = URLReport(
            url="https://payme-fake.uz",
            success=True,
            domain="payme-fake.uz",
            http_status=200,
            title="Payme Login",
            similarity_ai="Payme ga o'xshashlik: 85%. Xulosa: Fishing sahifa bo'lishi mumkin.",
        )
        out = format_url_report(report)
        assert "Payme" in out
        assert "85%" in out
        assert "Fishing" in out or "o'xshashlik" in out.lower()

    def test_format_report_with_whois_error(self):
        """Whois xatolik bilan hisobot."""
        report = URLReport(
            url="https://unknown.com",
            success=True,
            domain="unknown.com",
            similarity_note="Whois: Domain not found",
        )
        out = format_url_report(report)
        assert "Whois" in out
        assert "Domain not found" in out
