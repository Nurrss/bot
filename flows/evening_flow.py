from aiogram.utils.keyboard import InlineKeyboardBuilder

from storage.daily_queries import (
    save_check,
    add_reading,
    add_leetcode,
)

from storage.state_queries import (
    set_state,
    get_state,
    clear_state,
)

# ---------- STEPS ----------

STEPS = [
    "start",
    "morning_block",
    "ru_reading",
    "en_reading",
    "algo_reading",
    "podcast",
    "leetcode_level",
    "leetcode_minutes",
    "leetcode_more",
    "gym",
    "evening_ritual",
    "gratitude",
    "done",
]


def next_step(step: str) -> str:
    i = STEPS.index(step)
    return STEPS[min(i + 1, len(STEPS) - 1)]


# ---------- STATE HELPERS ----------

def set_step(user_id: int, step: str, lc_level: str | None = None):
    set_state(user_id, step, lc_level)


def get_step(user_id: int) -> str:
    step, _ = get_state(user_id)
    return step or "start"


def get_lc_level(user_id: int) -> str | None:
    _, level = get_state(user_id)
    return level


# ---------- KEYBOARDS ----------

def kb_start():
    b = InlineKeyboardBuilder()
    b.button(text="Начать", callback_data="ev:start")
    return b.as_markup()


def kb_yes_no(field: str):
    b = InlineKeyboardBuilder()
    b.button(text="✅ Да", callback_data=f"chk:{field}:1")
    b.button(text="❌ Нет", callback_data=f"chk:{field}:0")
    return b.as_markup()


def kb_reading(kind: str):
    b = InlineKeyboardBuilder()
    for p in (5, 10, 20, 50):
        b.button(text=f"+{p}", callback_data=f"read:{kind}:{p}")
    b.button(text="Сегодня не читал", callback_data=f"read:{kind}:0")
    b.button(text="Дальше", callback_data="ev:next")
    b.adjust(4, 1, 1)
    return b.as_markup()


def kb_lc_level():
    b = InlineKeyboardBuilder()
    b.button(text="Easy", callback_data="lc:level:easy")
    b.button(text="Medium", callback_data="lc:level:medium")
    b.button(text="Hard", callback_data="lc:level:hard")
    b.button(text="Больше не было", callback_data="ev:next")
    b.adjust(3, 1)
    return b.as_markup()


def kb_lc_minutes():
    b = InlineKeyboardBuilder()
    for m in (15, 30, 60):
        b.button(text=f"{m}", callback_data=f"lc:min:{m}")
    return b.as_markup()


def kb_lc_more():
    b = InlineKeyboardBuilder()
    b.button(text="➕ Ещё задача", callback_data="lc:more")
    b.button(text="➡️ Дальше", callback_data="ev:next")
    b.adjust(1, 1)
    return b.as_markup()


# ---------- FLOW ----------

async def start_evening(bot, user_id: int):
    set_step(user_id, "start")
    await bot.send_message(
        user_id,
        "🌙 Вечерний чек\n\nСпокойно отметим день.",
        reply_markup=kb_start(),
    )


async def show_step(bot, user_id: int):
    step = get_step(user_id)

    if step == "start":
        return

    if step == "morning_block":
        await bot.send_message(
            user_id,
            "🌅 Утренний блок выполнен?",
            reply_markup=kb_yes_no("morning_block"),
        )
        return

    if step == "ru_reading":
        await bot.send_message(
            user_id,
            "📕 Русская книга\nСколько сегодня прочитал?",
            reply_markup=kb_reading("ru"),
        )
        return

    if step == "en_reading":
        await bot.send_message(
            user_id,
            "📘 Английская книга",
            reply_markup=kb_reading("en"),
        )
        return

    if step == "algo_reading":
        await bot.send_message(
            user_id,
            "📗 Алгоритмы",
            reply_markup=kb_reading("algo"),
        )
        return

    if step == "podcast":
        await bot.send_message(
            user_id,
            "🎧 Подкаст сегодня был?",
            reply_markup=kb_yes_no("podcast"),
        )
        return

    if step == "leetcode_level":
        await bot.send_message(
            user_id,
            "🧠 LeetCode\nЗадача решена?",
            reply_markup=kb_lc_level(),
        )
        return

    if step == "leetcode_minutes":
        await bot.send_message(
            user_id,
            "⏱ Сколько минут ушло?",
            reply_markup=kb_lc_minutes(),
        )
        return

    if step == "leetcode_more":
        await bot.send_message(
            user_id,
            "Задача сохранена.",
            reply_markup=kb_lc_more(),
        )
        return

    if step == "gym":
        await bot.send_message(
            user_id,
            "🏋️ Зал сегодня был?",
            reply_markup=kb_yes_no("gym"),
        )
        return

    if step == "evening_ritual":
        await bot.send_message(
            user_id,
            "🌙 Вечерний ритуал сделал?",
            reply_markup=kb_yes_no("evening_ritual"),
        )
        return

    if step == "gratitude":
        await bot.send_message(
            user_id,
            "🤍 Записал благодарности?",
            reply_markup=kb_yes_no("gratitude"),
        )
        return

    if step == "done":
        await bot.send_message(
            user_id,
            "Готово."
        )
        clear_state(user_id)
        return
