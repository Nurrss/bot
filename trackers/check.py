from datetime import date
from storage.queries import save_check


def track(user_id: int, habit_id: int, done: bool):
    save_check(user_id, habit_id, date.today(), done)
