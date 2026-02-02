from datetime import date
from storage.db import get_conn


def today():
    return date.today().isoformat()


def set_state(user_id: int, step: str, lc_level: str | None = None):
    with get_conn() as c:
        c.execute("""
        INSERT INTO evening_state(user_id, d, step, lc_level)
        VALUES(?,?,?,?)
        ON CONFLICT(user_id, d)
        DO UPDATE SET step=excluded.step, lc_level=excluded.lc_level
        """, (user_id, today(), step, lc_level))


def get_state(user_id: int):
    with get_conn() as c:
        r = c.execute("""
        SELECT step, lc_level
        FROM evening_state
        WHERE user_id=? AND d=?
        """, (user_id, today())).fetchone()

        if not r:
            return None, None
        return r["step"], r["lc_level"]


def clear_state(user_id: int):
    with get_conn() as c:
        c.execute("""
        DELETE FROM evening_state
        WHERE user_id=? AND d=?
        """, (user_id, today()))
