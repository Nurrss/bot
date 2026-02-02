import asyncio
import os
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from scheduler import start_scheduler
from storage.db import init_db
from flows.morning_flow import send_morning
from flows.evening_flow import (
    start_evening,
    show_step,
    set_step,
    get_step,
    next_step,
)

from storage.daily_queries import (
    save_check,
    add_reading,
    add_leetcode,
)

from flows.books_flow import (
    show_books_menu,
    ask_book_title,
    handle_book_title,
    show_toggle_menu,
)
from storage.queries import set_book_active
from stats.weekly import build_weekly_report
from flows.evening_flow import get_lc_level
from stats.monthly import build_monthly_report



async def main():
    load_dotenv()

    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError("BOT_TOKEN not set")

    bot = Bot(token=token)
    dp = Dispatcher()

    init_db()
    start_scheduler(bot, 1239581445)

    # ---------- BASIC ----------

    @dp.message(Command("start"))
    async def cmd_start(msg: Message):
        await msg.answer("Привет! Я запущен ✅")

    @dp.message(Command("morning"))
    async def cmd_morning(msg: Message):
        await send_morning(bot, msg.from_user.id)

    @dp.message(Command("evening"))
    async def cmd_evening(msg: Message):
        await start_evening(bot, msg.from_user.id)

    # ---------- BOOKS (управление списком) ----------

    @dp.message(Command("books"))
    async def books_menu(msg: Message):
        await show_books_menu(msg)

    @dp.callback_query(lambda c: c.data == "books:add")
    async def books_add(cb: CallbackQuery):
        await ask_book_title(cb.message)
        await cb.answer()

    @dp.message(lambda msg: msg.text and not msg.text.startswith("/"))
    async def catch_book_title(msg: Message):
        await handle_book_title(msg)

    @dp.callback_query(lambda c: c.data == "books:toggle")
    async def books_toggle(cb: CallbackQuery):
        await show_toggle_menu(cb.message)
        await cb.answer()

    @dp.callback_query(lambda c: c.data.startswith("books:pause:"))
    async def book_pause(cb: CallbackQuery):
        book_id = int(cb.data.split(":")[-1])
        set_book_active(cb.from_user.id, book_id, False)
        await show_toggle_menu(cb.message)
        await cb.answer("⏸")

    @dp.callback_query(lambda c: c.data.startswith("books:resume:"))
    async def book_resume(cb: CallbackQuery):
        book_id = int(cb.data.split(":")[-1])
        set_book_active(cb.from_user.id, book_id, True)
        await show_toggle_menu(cb.message)
        await cb.answer("▶️")

    # ---------- EVENING FLOW (НОВЫЙ UX) ----------

    @dp.callback_query(lambda c: c.data == "ev:start")
    async def ev_start(cb: CallbackQuery):
        set_step(cb.from_user.id, "morning_block")
        await show_step(bot, cb.from_user.id)
        await cb.answer()

    @dp.callback_query(lambda c: c.data == "ev:next")
    async def ev_next(cb: CallbackQuery):
        step = get_step(cb.from_user.id)
        set_step(cb.from_user.id, next_step(step))
        await show_step(bot, cb.from_user.id)
        await cb.answer()

    @dp.callback_query(lambda c: c.data.startswith("chk:"))
    async def ev_check(cb: CallbackQuery):
        _, field, val = cb.data.split(":")
        save_check(cb.from_user.id, field, val == "1")
        step = get_step(cb.from_user.id)
        set_step(cb.from_user.id, next_step(step))
        await show_step(bot, cb.from_user.id)
        await cb.answer()

    @dp.callback_query(lambda c: c.data.startswith("read:"))
    async def ev_read(cb: CallbackQuery):
        _, kind, pages = cb.data.split(":")
        pages = int(pages)
        if pages > 0:
            add_reading(cb.from_user.id, kind, pages)
            await cb.answer(f"+{pages}")
        else:
            await cb.answer("Ок")

    @dp.callback_query(lambda c: c.data.startswith("lc:level:"))
    async def ev_lc_level(cb: CallbackQuery):
        level = cb.data.split(":")[2]
        set_step(cb.from_user.id, "leetcode_minutes", level)
        await show_step(bot, cb.from_user.id)
        await cb.answer()

    @dp.callback_query(lambda c: c.data.startswith("lc:min:"))
    async def ev_lc_min(cb: CallbackQuery):
        minutes = int(cb.data.split(":")[2])
        level = get_lc_level(cb.from_user.id)
        if level:
            add_leetcode(cb.from_user.id, level, minutes)
        set_step(cb.from_user.id, "leetcode_more")
        await show_step(bot, cb.from_user.id)
        await cb.answer("Сохранено")

    @dp.callback_query(lambda c: c.data == "lc:more")
    async def ev_lc_more(cb: CallbackQuery):
        set_step(cb.from_user.id, "leetcode_level")
        await show_step(bot, cb.from_user.id)
        await cb.answer()
    
    @dp.message(Command("weekly"))
    async def weekly_report(msg: Message):
        text = build_weekly_report(msg.from_user.id)
        await msg.answer(text)

    @dp.message(Command("monthly"))
    async def monthly_report(msg: Message):
        text = build_monthly_report(msg.from_user.id)
        await msg.answer(text)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
