"""
CyberShield UZ — kunlik avtomatik backup.
users.db va activity.log ni arxivlab ADMIN_ID ga yuboradi.
"""
import io
import zipfile
from pathlib import Path

from datetime import datetime


def create_backup_zip(data_dir: Path) -> io.BytesIO:
    """DATA_DIR dagi users.db va activity.log ni zip qilib bytes qaytaradi."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in ("users.db", "activity.log"):
            p = data_dir / name
            if p.exists():
                zf.write(p, name)
    buf.seek(0)
    return buf


async def send_daily_backup(bot, admin_id: int, data_dir: Path):
    """Backup zip yaratib admin ga yuborish."""
    from aiogram.types import BufferedInputFile

    buf = create_backup_zip(data_dir)
    name = f"cybershield_backup_{datetime.utcnow().strftime('%Y%m%d_%H%M')}Z.zip"
    doc = BufferedInputFile(buf.getvalue(), filename=name)
    await bot.send_document(
        chat_id=admin_id,
        document=doc,
        caption="Kunlik backup: users.db, activity.log",
    )
