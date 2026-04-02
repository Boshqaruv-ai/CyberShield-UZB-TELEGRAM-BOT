"""
Unit testlar: services.rate_limit — buyruq va APK yuklash tezligini cheklash.
"""
import os
import time
from unittest.mock import patch

import pytest

# Testlar uchun maxsus sozlamalar
os.environ["RATE_LIMIT_WINDOW"] = "60"  # 60 soniya
os.environ["RATE_LIMIT_CMD"] = "5"  # daqiqada 5 ta buyruq
os.environ["RATE_LIMIT_APK"] = "2"  # daqiqada 2 ta APK


class TestRateLimitConfig:
    """Rate limit konfiguratsiyasini tekshirish."""

    def test_rate_limit_window(self):
        """Oyna uzunligi 60 soniya."""
        from services import rate_limit
        assert rate_limit._window == 60

    def test_rate_limit_cmd_max(self):
        """Buyruq limiti 5 ta."""
        from services import rate_limit
        assert rate_limit._max_cmd == 5

    def test_rate_limit_apk_max(self):
        """APK limiti 2 ta."""
        from services import rate_limit
        assert rate_limit._max_apk == 2


class TestCheckRateLimit:
    """check_rate_limit() funksiyasini tekshirish."""

    def setup_method(self):
        """Har bir testdan oldin store ni tozalash."""
        from services import rate_limit
        rate_limit._store.clear()

    def test_first_request_allowed(self):
        """Birinchi so'rov ruxsat etiladi."""
        from services.rate_limit import check_rate_limit
        result = check_rate_limit(user_id=123, key="cmd")
        assert result is True

    def test_within_limit_allowed(self):
        """Limit ichida so'rovlar ruxsat."""
        from services.rate_limit import check_rate_limit
        # 3 ta so'rov (limit 5)
        for _ in range(3):
            result = check_rate_limit(user_id=456, key="cmd")
            assert result is True

    def test_exceed_limit_blocked(self):
        """Limitdan oshsa bloklangan."""
        from services.rate_limit import check_rate_limit
        # 5 ta so'rov (limit)
        for i in range(5):
            result = check_rate_limit(user_id=789, key="cmd")
            assert result is True, f"{i+1}-so'rov bloklandi"

        # 6-chi so'rov bloklangan
        result = check_rate_limit(user_id=789, key="cmd")
        assert result is False

    def test_apk_limit_separate(self):
        """APK limiti alohida hisoblanadi."""
        from services.rate_limit import check_rate_limit
        # 2 ta APK (limit)
        for i in range(2):
            result = check_rate_limit(user_id=111, key="apk")
            assert result is True, f"{i+1}-APK bloklandi"

        # 3-chi APK bloklangan
        result = check_rate_limit(user_id=111, key="apk")
        assert result is False

    def test_different_users_independent(self):
        """Turli foydalanuvchilar mustaqil."""
        from services.rate_limit import check_rate_limit
        # User 1 limitni to'ldiradi
        for _ in range(5):
            check_rate_limit(user_id=222, key="cmd")

        # User 2 hali ruxsat olishi kerak
        result = check_rate_limit(user_id=333, key="cmd")
        assert result is True

    def test_different_keys_independent(self):
        """Turli key lar mustaqil."""
        from services.rate_limit import check_rate_limit
        # CMD limitni to'ldirish
        for _ in range(5):
            check_rate_limit(user_id=444, key="cmd")

        # APK hali ruxsat olishi kerak
        result = check_rate_limit(user_id=444, key="apk")
        assert result is True

    def test_limit_disabled_zero(self):
        """Limit 0 bo'lsa o'chirilgan (har doim True)."""
        with patch("services.rate_limit._max_cmd", 0):
            from services.rate_limit import check_rate_limit
            # 100 ta so'rov ham ruxsat
            for _ in range(100):
                result = check_rate_limit(user_id=555, key="cmd")
                assert result is True

    def test_window_expiration(self):
        """Oyna tugasa, limit qayta ishga tushadi."""
        from services import rate_limit
        from services.rate_limit import check_rate_limit

        # Limitni to'ldirish
        for _ in range(5):
            check_rate_limit(user_id=666, key="cmd")

        # Bloklanganligini tekshirish
        assert check_rate_limit(user_id=666, key="cmd") is False

        # Vaqtni oldinga surish (61 soniya)
        old_time = time.time()
        new_time = old_time + 61

        # Store dagi vaqtni yangilash (mock orqali)
        with patch("services.rate_limit.time.time", return_value=new_time):
            # Eski yozuvlar o'chiriladi, yangi so'rov ruxsat
            result = check_rate_limit(user_id=666, key="cmd")
            assert result is True


class TestRateLimitEdgeCases:
    """Chekka holatlar."""

    def setup_method(self):
        """Har bir testdan oldin store ni tozalash."""
        from services import rate_limit
        rate_limit._store.clear()

    def test_same_user_same_key_stores_timestamps(self):
        """Bir xil user va key uchun vaqt saqlanadi."""
        from services import rate_limit
        from services.rate_limit import check_rate_limit

        check_rate_limit(user_id=777, key="cmd")
        check_rate_limit(user_id=777, key="cmd")

        key = (777, "cmd")
        assert len(rate_limit._store[key]) == 2

    def test_cleanup_old_entries(self):
        """Eski yozuvlar tozalanadi."""
        from services import rate_limit
        from services.rate_limit import check_rate_limit

        old_time = time.time() - 120  # 2 daqiqa oldin
        key = (888, "cmd")
        rate_limit._store[key] = [old_time, old_time + 1]

        # Yangi so'rov (60 soniyali window)
        with patch("services.rate_limit.time.time", return_value=time.time()):
            check_rate_limit(user_id=888, key="cmd")
            # Eski yozuvlar o'chirilgan bo'lishi kerak
            assert len(rate_limit._store[key]) <= 2
