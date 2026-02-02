from datetime import date
from storage.queries import save_timer_level


def track(user_id: int, habit_id: int, minutes: int, level: str):
    save_timer_level(user_id, habit_id, date.today(), minutes, level)
