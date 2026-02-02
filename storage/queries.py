from datetime import date
from storage.db import get_conn


# ---------- USERS ----------

def upsert_user(user_id: int, morning: str, evening: str, tz: str):
    with get_conn() as c:
        c.execute("""
        INSERT INTO users(user_id, morning_time, evening_time, tz)
        VALUES(?,?,?,?)
        ON CONFLICT(user_id) DO UPDATE SET
            morning_time=excluded.morning_time,
            evening_time=excluded.evening_time,
            tz=excluded.tz
        """, (user_id, morning, evening, tz))


# ---------- HABITS ----------

def list_active_habits():
    with get_conn() as c:
        rows = c.execute("""
        SELECT * FROM habits WHERE active=1 ORDER BY id
        """).fetchall()
        return [dict(r) for r in rows]


def save_check(user_id: int, habit_id: int, d: date, done: bool):
    with get_conn() as c:
        c.execute("""
        INSERT INTO habit_logs(user_id, d, habit_id, value_int)
        VALUES(?,?,?,?)
        ON CONFLICT(user_id, d, habit_id)
        DO UPDATE SET value_int=excluded.value_int
        """, (user_id, d.isoformat(), habit_id, 1 if done else 0))


def save_timer_level(user_id: int, habit_id: int, d: date, minutes: int, level: str):
    with get_conn() as c:
        c.execute("""
        INSERT INTO habit_logs(user_id, d, habit_id, value_int, value_text)
        VALUES(?,?,?,?,?)
        ON CONFLICT(user_id, d, habit_id)
        DO UPDATE SET
            value_int=excluded.value_int,
            value_text=excluded.value_text
        """, (user_id, d.isoformat(), habit_id, minutes, level))


# ---------- BOOKS ----------

def add_book(user_id: int, title: str):
    with get_conn() as c:
        c.execute("""
        INSERT INTO books(user_id, title, active)
        VALUES(?,?,1)
        """, (user_id, title))


def list_active_books(user_id: int):
    with get_conn() as c:
        rows = c.execute("""
        SELECT * FROM books
        WHERE user_id=? AND active=1
        ORDER BY id
        """, (user_id,)).fetchall()
        return [dict(r) for r in rows]



def add_book_pages(user_id: int, book_id: int, d: date, pages: int):
    with get_conn() as c:
        r = c.execute("""
        SELECT pages FROM book_logs
        WHERE user_id=? AND d=? AND book_id=?
        """, (user_id, d.isoformat(), book_id)).fetchone()

        if r:
            c.execute("""
            UPDATE book_logs
            SET pages=pages+?
            WHERE user_id=? AND d=? AND book_id=?
            """, (pages, user_id, d.isoformat(), book_id))
        else:
            c.execute("""
            INSERT INTO book_logs(user_id, d, book_id, pages)
            VALUES(?,?,?,?)
            """, (user_id, d.isoformat(), book_id, pages))

def list_all_books(user_id: int):
    with get_conn() as c:
        rows = c.execute("""
        SELECT * FROM books
        WHERE user_id=?
        ORDER BY id
        """, (user_id,)).fetchall()
        return [dict(r) for r in rows]


def set_book_active(user_id: int, book_id: int, active: bool):
    with get_conn() as c:
        c.execute("""
        UPDATE books
        SET active=?
        WHERE user_id=? AND id=?
        """, (1 if active else 0, user_id, book_id))
