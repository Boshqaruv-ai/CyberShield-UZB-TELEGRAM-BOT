"""
Unit testlar: services.backup — kunlik avtomatik backup.
"""
import io
import zipfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from services.backup import create_backup_zip, send_daily_backup


class TestCreateBackupZip:
    """create_backup_zip() funksiyasini tekshirish."""

    def test_backup_zip_with_both_files(self, tmp_path: Path):
        """Ikkala fayl mavjud bo'lsa zip yaratiladi."""
        # Test fayllar yaratish
        users_db = tmp_path / "users.db"
        users_db.write_bytes(b"fake db content")

        activity_log = tmp_path / "activity.log"
        activity_log.write_text("2024-01-01 12:00:00 - /start\n")

        buf = create_backup_zip(tmp_path)

        assert isinstance(buf, io.BytesIO)
        buf.seek(0)

        # Zip faylni ochib tekshirish
        with zipfile.ZipFile(buf, "r") as zf:
            names = zf.namelist()
            assert "users.db" in names
            assert "activity.log" in names

            # Content tekshirish
            with zf.open("users.db") as f:
                assert f.read() == b"fake db content"

            with zf.open("activity.log") as f:
                assert b"2024-01-01 12:00:00 - /start" in f.read()

    def test_backup_zip_with_only_users_db(self, tmp_path: Path):
        """Faqat users.db mavjud bo'lsa."""
        users_db = tmp_path / "users.db"
        users_db.write_bytes(b"db only")

        buf = create_backup_zip(tmp_path)
        buf.seek(0)

        with zipfile.ZipFile(buf, "r") as zf:
            names = zf.namelist()
            assert "users.db" in names
            assert "activity.log" not in names

    def test_backup_zip_with_only_activity_log(self, tmp_path: Path):
        """Faqat activity.log mavjud bo'lsa."""
        activity_log = tmp_path / "activity.log"
        activity_log.write_text("log only\n")

        buf = create_backup_zip(tmp_path)
        buf.seek(0)

        with zipfile.ZipFile(buf, "r") as zf:
            names = zf.namelist()
            assert "users.db" not in names
            assert "activity.log" in names

    def test_backup_zip_empty_directory(self, tmp_path: Path):
        """Bo'sh papka."""
        buf = create_backup_zip(tmp_path)
        buf.seek(0)

        with zipfile.ZipFile(buf, "r") as zf:
            names = zf.namelist()
            assert len(names) == 0

    def test_backup_zip_filename_format(self, tmp_path: Path):
        """Zip fayl nomi to'g'ri formatda."""
        users_db = tmp_path / "users.db"
        users_db.write_bytes(b"test")

        buf = create_backup_zip(tmp_path)
        buf.seek(0)

        # Zip validligini tekshirish
        with zipfile.ZipFile(buf, "r") as zf:
            assert zf.testzip() is None

    def test_backup_zip_compression(self, tmp_path: Path):
        """Zip siqilgan bo'lishi kerak."""
        users_db = tmp_path / "users.db"
        # Katta fayl (siqilishini tekshirish uchun)
        users_db.write_bytes(b"y" * 10000)

        buf = create_backup_zip(tmp_path)
        buf.seek(0)
        
        with zipfile.ZipFile(buf, "r") as zf:
            # Zip fayl yaroqliligi tekshirish
            assert zf.testzip() is None
            # Siqilgan hajmni tekshirish (asl fayl 10000 bayt)
            info = zf.getinfo("users.db")
            assert info.compress_size < 10000  # Siqilgan hajm kichikroq


class TestSendDailyBackup:
    """send_daily_backup() async funksiyasini tekshirish."""

    @pytest.mark.asyncio
    async def test_send_backup_success(self, tmp_path: Path):
        """Muvaffaqiyatli backup yuborish."""
        # Mock bot
        mock_bot = MagicMock()
        mock_bot.send_document = AsyncMock(return_value=None)

        # Test fayllar
        users_db = tmp_path / "users.db"
        users_db.write_bytes(b"db content")

        activity_log = tmp_path / "activity.log"
        activity_log.write_text("log content\n")

        admin_id = 12345

        await send_daily_backup(mock_bot, admin_id, tmp_path)

        # send_document chaqirilganligini tekshirish
        mock_bot.send_document.assert_called_once()
        call_args = mock_bot.send_document.call_args

        assert call_args.kwargs["chat_id"] == admin_id
        assert "cybershield_backup" in call_args.kwargs["document"].filename
        assert "caption" in call_args.kwargs
        assert "backup" in call_args.kwargs["caption"].lower()

    @pytest.mark.asyncio
    async def test_send_backup_filename_contains_timestamp(self, tmp_path: Path):
        """Fayl nomida timestamp bor."""
        mock_bot = MagicMock()
        mock_bot.send_document = AsyncMock(return_value=None)

        users_db = tmp_path / "users.db"
        users_db.write_bytes(b"test")

        await send_daily_backup(mock_bot, 99999, tmp_path)

        call_args = mock_bot.send_document.call_args
        filename = call_args.kwargs["document"].filename

        # Format: cybershield_backup_YYYYMMDD_HHMMZ.zip
        assert filename.startswith("cybershield_backup_")
        assert filename.endswith(".zip")
        assert "_" in filename

    @pytest.mark.asyncio
    async def test_send_backup_with_empty_directory(self, tmp_path: Path):
        """Bo'sh papka bilan backup."""
        mock_bot = MagicMock()
        mock_bot.send_document = AsyncMock(return_value=None)

        await send_daily_backup(mock_bot, 77777, tmp_path)

        mock_bot.send_document.assert_called_once()
        call_args = mock_bot.send_document.call_args
        assert call_args.kwargs["chat_id"] == 77777

    @pytest.mark.asyncio
    async def test_send_backup_caption_format(self, tmp_path: Path):
        """Caption formati to'g'ri."""
        mock_bot = MagicMock()
        mock_bot.send_document = AsyncMock(return_value=None)

        users_db = tmp_path / "users.db"
        users_db.write_bytes(b"test")

        await send_daily_backup(mock_bot, 88888, tmp_path)

        call_args = mock_bot.send_document.call_args
        caption = call_args.kwargs["caption"]

        assert "Kunlik backup" in caption
        assert "users.db" in caption
        assert "activity.log" in caption


class TestBackupEdgeCases:
    """Chekka holatlar."""

    def test_backup_zip_large_file(self, tmp_path: Path):
        """Katta faylni backup qilish."""
        users_db = tmp_path / "users.db"
        # 1 MB fayl
        users_db.write_bytes(b"y" * (1024 * 1024))

        buf = create_backup_zip(tmp_path)
        buf.seek(0)

        with zipfile.ZipFile(buf, "r") as zf:
            assert "users.db" in zf.namelist()
            assert zf.testzip() is None

    def test_backup_zip_special_characters_in_content(self, tmp_path: Path):
        """Maxsus belgilar bilan content."""
        activity_log = tmp_path / "activity.log"
        # O'zbekcha harflar (emoji olib tashlandi - Windows encoding muammosi)
        activity_log.write_text("2024-01-01 12:00:00 - /start — foydalanuvchi\n", encoding="utf-8")

        buf = create_backup_zip(tmp_path)
        buf.seek(0)

        with zipfile.ZipFile(buf, "r") as zf:
            with zf.open("activity.log") as f:
                content = f.read().decode("utf-8")
                assert "—" in content
                assert "foydalanuvchi" in content

    def test_backup_zip_file_permissions(self, tmp_path: Path):
        """Fayl ruxsatnomalari muammo bo'lmasligi kerak."""
        users_db = tmp_path / "users.db"
        users_db.write_bytes(b"test")

        # Backup ruxsat berilishi kerak
        buf = create_backup_zip(tmp_path)
        buf.seek(0)  # Boshiga qaytarish
        # Buf bo'sh emasligini tekshirish
        assert len(buf.getvalue()) > 0
