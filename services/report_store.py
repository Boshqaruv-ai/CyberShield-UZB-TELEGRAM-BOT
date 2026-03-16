"""
CyberShield UZ — hisobotlarni saqlash (WebApp ko'rsatishi uchun).
"""
import json
import sqlite3
import uuid
from pathlib import Path
from datetime import datetime


def _reports_db(data_dir: Path) -> Path:
    return data_dir / "reports.db"


def init_reports_db(data_dir: Path):
    data_dir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(_reports_db(data_dir)))
    conn.execute(
        """CREATE TABLE IF NOT EXISTS reports
        (id TEXT PRIMARY KEY, type TEXT, data TEXT, created_at TEXT)"""
    )
    conn.commit()
    conn.close()


def save_report(data_dir: Path, report_type: str, data: dict) -> str:
    """Hisobotni saqlab id qaytaradi."""
    init_reports_db(data_dir)
    report_id = str(uuid.uuid4())[:8]
    conn = sqlite3.connect(str(_reports_db(data_dir)))
    conn.execute(
        "INSERT INTO reports (id, type, data, created_at) VALUES (?, ?, ?, ?)",
        (report_id, report_type, json.dumps(data, ensure_ascii=False), datetime.utcnow().isoformat()),
    )
    conn.commit()
    conn.close()
    return report_id


def get_report(data_dir: Path, report_id: str) -> dict | None:
    """Id bo'yicha hisobotni olish."""
    conn = sqlite3.connect(str(_reports_db(data_dir)))
    row = conn.execute(
        "SELECT type, data FROM reports WHERE id = ?",
        (report_id,),
    ).fetchone()
    conn.close()
    if not row:
        return None
    return {"id": report_id, "type": row[0], "data": json.loads(row[1])}


def _summary_from_data(report_type: str, data: dict) -> str:
    """Hisobot tipiga qarab qisqa summary matn."""
    if report_type == "apk":
        return (data.get("package") or "—")[:60]
    if report_type == "url":
        return (data.get("url") or data.get("domain") or "—")[:60]
    if report_type == "trap":
        return (data.get("ip") or data.get("trap_id") or "—")[:60]
    return "—"


def list_reports(
    data_dir: Path,
    limit: int = 50,
    report_type: str | None = None,
) -> list[dict]:
    """Oxirgi hisobotlarni ro'yxatini qaytaradi (created_at kamayish tartibida)."""
    init_reports_db(data_dir)
    if not _reports_db(data_dir).exists():
        return []
    conn = sqlite3.connect(str(_reports_db(data_dir)))
    if report_type:
        cursor = conn.execute(
            "SELECT id, type, data, created_at FROM reports WHERE type = ? ORDER BY created_at DESC LIMIT ?",
            (report_type, limit),
        )
    else:
        cursor = conn.execute(
            "SELECT id, type, data, created_at FROM reports ORDER BY created_at DESC LIMIT ?",
            (limit,),
        )
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        id_, type_, data_json, created_at = row
        data = json.loads(data_json) if isinstance(data_json, str) else data_json
        result.append({
            "id": id_,
            "type": type_,
            "created_at": created_at,
            "summary": _summary_from_data(type_, data),
        })
    return result
