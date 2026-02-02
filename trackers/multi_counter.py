from datetime import date
from storage.queries import add_book_pages


def track(user_id: int, book_id: int, pages: int):
    add_book_pages(user_id, book_id, date.today(), pages)
