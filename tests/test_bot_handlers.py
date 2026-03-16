"""
Integration testlar: /start va whitelist (kirish taqiqlangan).
"""
import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

# Env bot yuklanishidan oldin (bot.py importida API_TOKEN, ADMIN_ID olinadi)
os.environ.setdefault("API_TOKEN", "123456:TestToken")
os.environ.setdefault("ADMIN_ID", "12345")


def _make_message(from_user_id: int, text: str = "/start"):
    """Fake Message (handlerlar await message.answer ishlatadi)."""
    msg = MagicMock()
    msg.text = text
    msg.from_user = MagicMock()
    msg.from_user.id = from_user_id
    msg.answer = AsyncMock(return_value=None)
    return msg


@pytest.mark.asyncio
async def test_start_rejects_non_staff():
    """Ro'yxatda yo'q foydalanuvchi /start da 'Kirish taqiqlangan' oladi."""
    import bot as bot_module
    with patch.object(bot_module, "is_staff", return_value=False):
        with patch.object(bot_module, "check_rate_limit", return_value=True):
            msg = _make_message(from_user_id=99999)
            await bot_module.cmd_start(msg)
            msg.answer.assert_called_once()
            call_args = msg.answer.call_args[0][0]
            assert "taqiqlangan" in call_args or "maxsus xodim" in call_args.lower()


@pytest.mark.asyncio
async def test_start_allows_staff():
    """Ro'yxatdagi xodim /start da menyu matnini oladi."""
    import bot as bot_module
    with patch.object(bot_module, "is_staff", return_value=True):
        with patch.object(bot_module, "check_rate_limit", return_value=True):
            with patch.object(bot_module, "log_activity"):
                msg = _make_message(from_user_id=12345)
                await bot_module.cmd_start(msg)
                msg.answer.assert_called_once()
                call_args = msg.answer.call_args[0][0]
                assert "CyberShield" in call_args or "xush kelibsiz" in call_args
                assert "/scan_apk" in call_args or "APK" in call_args
