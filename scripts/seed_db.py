"""
CyberShield UZ — SQLite staff jadvalini init qilish (faqat dev).
ADMIN_ID .env dan olinadi; kerak bo'lsa demo staff qo'shish.
"""
import os
import sqlite3

from dotenv import load_dotenv

load_dotenv()
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

def main():
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS staff (user_id INTEGER PRIMARY KEY, added_by INTEGER)"
    )
    if ADMIN_ID:
        cur.execute(
            "INSERT OR IGNORE INTO staff (user_id, added_by) VALUES (?, ?)",
            (ADMIN_ID, 0),
        )
    conn.commit()
    conn.close()
    print("users.db tayyor. Admin ID:", ADMIN_ID)

if __name__ == "__main__":
    main()
