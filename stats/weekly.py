from datetime import date, timedelta
from storage.stats_queries import (
    weekly_checks,
    weekly_reading,
    weekly_leetcode,
)


def week_range():
    today = date.today()
    start = today - timedelta(days=today.weekday())
    end = start + timedelta(days=6)
    return start.isoformat(), end.isoformat()


def build_weekly_report(user_id: int) -> str:
    start, end = week_range()

    checks = weekly_checks(user_id, start, end)
    reading = weekly_reading(user_id, start, end)
    lc = weekly_leetcode(user_id, start, end)

    lines = ["📊 Итоги недели\n"]

    lines.append(f"🌅 Утренний блок: {checks['morning_block']} / {checks['days']}")
    lines.append(f"🎧 Подкаст: {checks['podcast']} / {checks['days']}")
    lines.append(f"🏋️ Зал: {checks['gym']} / {checks['days']}")
    lines.append(f"🌙 Вечерний ритуал: {checks['evening_ritual']} / {checks['days']}")
    lines.append(f"🤍 Благодарность: {checks['gratitude']} / {checks['days']}")

    lines.append("\n📚 Чтение:")
    lines.append(f"📕 Русская: {reading.get('ru', 0)} стр")
    lines.append(f"📘 Английская: {reading.get('en', 0)} стр")
    lines.append(f"📗 Алгоритмы: {reading.get('algo', 0)} стр")

    lines.append("\n🧠 LeetCode:")
    total_min = 0
    for r in lc:
        lines.append(f"• {r['level'].capitalize()}: {r['cnt']}")
        total_min += r["minutes"] or 0

    lines.append(f"• Всего минут: {total_min}")

    return "\n".join(lines)
