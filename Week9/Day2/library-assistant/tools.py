import json
from pathlib import Path
from typing import Any, Callable

DEFAULT_BOOKS_PATH = Path(__file__).resolve().parent / "books.json"

find_book_tool = {
    "type": "function",
    "function": {
        "name": "find_book",
        "description": "Find a library book using its title.",
        "parameters": {
            "type": "object",
            "properties": {"title": {"type": "string"}},
            "required": ["title"],
            "additionalProperties": False,
        },
    },
}

check_availability_tool = {
    "type": "function",
    "function": {
        "name": "check_availability",
        "description": "Check the number of available copies for a book using its book_id.",
        "parameters": {
            "type": "object",
            "properties": {"book_id": {"type": "string"}},
            "required": ["book_id"],
            "additionalProperties": False,
        },
    },
}


def load_books(books_path: str | Path | None = None) -> list[dict[str, Any]]:
    """Load and validate the library catalog JSON file."""
    path = Path(books_path) if books_path is not None else DEFAULT_BOOKS_PATH
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("books.json must contain a JSON list of book records.")
    return data


def find_book(title: str, books_path: str | Path | None = None) -> dict[str, Any]:
    """Find a book by exact title match ignoring surrounding whitespace and capitalization."""
    cleaned_title = title.strip()
    normalized_query = cleaned_title.casefold()
    books = load_books(books_path)

    for book in books:
        record_title = str(book.get("title", "")).strip()
        if record_title.casefold() == normalized_query:
            return {
                "found": True,
                "book_id": str(book["book_id"]),
                "title": record_title,
            }

    return {
        "found": False,
        "book_id": None,
        "title": cleaned_title,
    }


def check_availability(book_id: str, books_path: str | Path | None = None) -> dict[str, Any]:
    """Look up a book_id and return available copies or a distinct not-found error."""
    cleaned_id = book_id.strip()
    normalized_id = cleaned_id.casefold()
    books = load_books(books_path)

    for book in books:
        record_id = str(book.get("book_id", "")).strip()
        if record_id.casefold() == normalized_id:
            return {
                "book_id": record_id,
                "available_copies": int(book["available_copies"]),
            }

    return {
        "book_id": cleaned_id,
        "error": "book_id_not_found",
    }


ALLOWED_TOOLS: dict[str, Callable[..., dict[str, Any]]] = {
    "find_book": find_book,
    "check_availability": check_availability,
}
