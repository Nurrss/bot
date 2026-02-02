import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path("bot.sqlite3")


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as c:
        cur = c.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            morning_time TEXT NOT NULL,
            evening_time TEXT NOT NULL,
            tz TEXT NOT NULL
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,     -- check | timer_level
            emoji TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS habit_logs (
            user_id INTEGER NOT NULL,
            d TEXT NOT NULL,
            habit_id INTEGER NOT NULL,
            value_int INTEGER NULL,
            value_text TEXT NULL,
            PRIMARY KEY(user_id, d, habit_id)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            active INTEGER NOT NULL DEFAULT 1
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS book_logs (
            user_id INTEGER NOT NULL,
            d TEXT NOT NULL,
            book_id INTEGER NOT NULL,
            pages INTEGER NOT NULL,
            PRIMARY KEY(user_id, d, book_id)
        )
        """)

        # seed habits once
        cur.execute("SELECT COUNT(*) AS n FROM habits")
        if cur.fetchone()["n"] == 0:
            cur.executemany(
                "INSERT INTO habits(name, type, emoji, active) VALUES(?,?,?,1)",
                [
                    ("Зал", "check", "🏋️‍♂️"),
                    ("Утренний ритуал", "check", "🌅"),
                    ("Лекция утром", "check", "🎓"),
                    ("LeetCode", "timer_level", "🧠"),
                ],
            )

        cur.execute("""
        CREATE TABLE IF NOT EXISTS daily_checks (
            user_id INTEGER NOT NULL,
            d TEXT NOT NULL,

            morning_block INTEGER,
            podcast INTEGER,
            gym INTEGER,
            evening_ritual INTEGER,
            gratitude INTEGER,

            PRIMARY KEY(user_id, d)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS reading_logs (
            user_id INTEGER NOT NULL,
            d TEXT NOT NULL,
            kind TEXT NOT NULL,   -- ru | en | algo
            pages INTEGER NOT NULL,

            PRIMARY KEY(user_id, d, kind)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS leetcode_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            d TEXT NOT NULL,
            level TEXT NOT NULL,     -- easy | medium | hard
            minutes INTEGER NOT NULL
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS evening_state (
            user_id INTEGER NOT NULL,
            d TEXT NOT NULL,
            step TEXT NOT NULL,
            lc_level TEXT NULL,
            PRIMARY KEY(user_id, d)
        )
        """)
