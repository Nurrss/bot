from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class User:
    user_id: int
    morning_time: str
    evening_time: str
    tz: str


@dataclass
class Habit:
    id: int
    name: str
    type: str   # check | counter | timer_level | multi_counter
    emoji: str
    active: bool


@dataclass
class HabitLog:
    user_id: int
    d: date
    habit_id: int
    value_int: Optional[int]
    value_text: Optional[str]


@dataclass
class Book:
    id: int
    user_id: int
    title: str
    active: bool


@dataclass
class BookLog:
    user_id: int
    d: date
    book_id: int
    pages: int
