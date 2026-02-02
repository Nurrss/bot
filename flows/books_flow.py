from aiogram.types import InlineKeyboardMarkup, CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from storage.queries import (
    list_active_books,
    list_all_books,
    add_book,
    set_book_active,
)


# --------- KEYBOARDS ---------

def kb_books_main():
    b = InlineKeyboardBuilder()
    b.button(text="➕ Добавить книгу", callback_data="books:add")
    b.button(text="⏸ Пауза / ▶️ Вернуть", callback_data="books:toggle")
    b.button(text="⬅️ Назад", callback_data="nav:home")
    b.adjust(1, 1, 1)
    return b.as_markup()


def kb_books_toggle(books):
    b = InlineKeyboardBuilder()
    for book in books:
        if book["active"]:
            b.button(
                text=f"⏸ {book['title']}",
                callback_data=f"books:pause:{book['id']}",
            )
        else:
            b.button(
                text=f"▶️ {book['title']}",
                callback_data=f"books:resume:{book['id']}",
            )
    b.button(text="⬅️ Назад", callback_data="books:menu")
    b.adjust(1)
    return b.as_markup()


# --------- SCREENS ---------

async def show_books_menu(msg: Message):
    books = list_active_books(msg.from_user.id)

    if not books:
        text = "📚 Книг пока нет."
    else:
        lines = ["📚 Ты сейчас читаешь:"]
        for b in books:
            lines.append(f"• {b['title']}")
        text = "\n".join(lines)

    await msg.answer(text, reply_markup=kb_books_main())


async def ask_book_title(msg: Message):
    await msg.answer("📘 Напиши название книги одним сообщением.")


async def handle_book_title(msg: Message):
    title = msg.text.strip()
    if len(title) < 2:
        await msg.answer("Название слишком короткое. Попробуй ещё раз.")
        return

    add_book(msg.from_user.id, title)
    await msg.answer(f"Добавил книгу: {title}")
    await show_books_menu(msg)


async def show_toggle_menu(msg: Message):
    books = list_all_books(msg.from_user.id)
    if not books:
        await msg.answer("Книг пока нет.")
        return

    await msg.answer(
        "⏸ Пауза / ▶️ Возобновить:",
        reply_markup=kb_books_toggle(books),
    )
