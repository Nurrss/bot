from datetime import date
from storage.db import get_conn


def today():
    return date.today().isoformat()


def save_check(user_id: int, field: str, value: bool):
    with get_conn() as c:
        c.execute(f"""
        INSERT INTO daily_checks(user_id, d, {field})
        VALUES(?,?,?)
        ON CONFLICT(user_id, d)
        DO UPDATE SET {field}=excluded.{field}
        """, (user_id, today(), 1 if value else 0))


def add_reading(user_id: int, kind: str, pages: int):
    with get_conn() as c:
        r = c.execute("""
        SELECT pages FROM reading_logs
        WHERE user_id=? AND d=? AND kind=?
        """, (user_id, today(), kind)).fetchone()

        if r:
            c.execute("""
            UPDATE reading_logs
            SET pages = pages + ?
            WHERE user_id=? AND d=? AND kind=?
            """, (pages, user_id, today(), kind))
        else:
            c.execute("""
            INSERT INTO reading_logs(user_id, d, kind, pages)
            VALUES(?,?,?,?)
            """, (user_id, today(), kind, pages))


def add_leetcode(user_id: int, level: str, minutes: int):
    with get_conn() as c:
        c.execute("""
        INSERT INTO leetcode_logs(user_id, d, level, minutes)
        VALUES(?,?,?,?)
        """, (user_id, today(), level, minutes))
