from storage.db import get_conn


def weekly_checks(user_id: int, start: str, end: str):
    with get_conn() as c:
        return c.execute("""
        SELECT
            SUM(morning_block) as morning_block,
            SUM(podcast) as podcast,
            SUM(gym) as gym,
            SUM(evening_ritual) as evening_ritual,
            SUM(gratitude) as gratitude,
            COUNT(*) as days
        FROM daily_checks
        WHERE user_id=? AND d BETWEEN ? AND ?
        """, (user_id, start, end)).fetchone()


def weekly_reading(user_id: int, start: str, end: str):
    with get_conn() as c:
        rows = c.execute("""
        SELECT kind, SUM(pages) as pages
        FROM reading_logs
        WHERE user_id=? AND d BETWEEN ? AND ?
        GROUP BY kind
        """, (user_id, start, end)).fetchall()
        return {r["kind"]: r["pages"] for r in rows}


def weekly_leetcode(user_id: int, start: str, end: str):
    with get_conn() as c:
        rows = c.execute("""
        SELECT level, COUNT(*) as cnt, SUM(minutes) as minutes
        FROM leetcode_logs
        WHERE user_id=? AND d BETWEEN ? AND ?
        GROUP BY level
        """, (user_id, start, end)).fetchall()
        return rows
