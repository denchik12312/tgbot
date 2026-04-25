
from typing import TypeVar

T = TypeVar("T")


def paginate(items: list[T], page: int, per_page: int = 10) -> tuple[list[T], int]:
    total_pages = (len(items) + per_page - 1) // per_page
    start = page * per_page
    end = start + per_page
    return items[start:end], total_pages
