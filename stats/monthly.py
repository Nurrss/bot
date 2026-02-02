from datetime import date
from storage.stats_queries import (
    weekly_checks,
    weekly_reading,
    weekly_leetcode,
)


def month_range():
    today = date.today()
    start = today.replace(day=1)
    if today.month == 12:
        end = today.replace(year=today.year + 1, month=1, day=1)
    else:
        end = today.replace(month=today.month + 1, day=1)
    return start.isoformat(), end.isoformat()


def build_monthly_report(user_id: int) -> str:
    start, end = month_range()

    checks = weekly_checks(user_id, start, end)
    reading = weekly_reading(user_id, start, end)
    lc = weekly_leetcode(user_id, start, end)

    lines = ["📆 Итоги месяца\n"]

    lines.append(f"🌅 Утренний блок: {checks['morning_block'] or 0}")
    lines.append(f"🎧 Подкаст: {checks['podcast'] or 0}")
    lines.append(f"🏋️ Зал: {checks['gym'] or 0}")
    lines.append(f"🌙 Вечерний ритуал: {checks['evening_ritual'] or 0}")
    lines.append(f"🤍 Благодарность: {checks['gratitude'] or 0}")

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
