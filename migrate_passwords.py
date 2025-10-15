import sqlite3
import bcrypt
import os

DB = os.getenv("DATABASE_PATH", "data.db")

def looks_like_bcrypt(s: str) -> bool:
    return s.startswith("$2a$") or s.startswith("$2b$") or s.startswith("$2y$")

def migrate():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT id, username, password FROM users")
    rows = cur.fetchall()
    updated = 0
    for uid, username, pwd in rows:
        if pwd is None:
            continue
        if looks_like_bcrypt(pwd):
            continue
        hashed = bcrypt.hashpw(pwd.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        cur.execute("UPDATE users SET password = ? WHERE id = ?", (hashed, uid))
        updated += 1
        print(f"Hashed user {username} (id={uid})")
    conn.commit()
    conn.close()
    print(f"Done. {updated} passwords updated.")

if __name__ == "__main__":
    migrate()
