from datetime import date
from typing import Annotated, Self

from pydantic import ConfigDict, NonNegativeInt, PositiveInt, StringConstraints

from app.dto.base_dto import BaseDTO, NotBlankStr
from app.entity import Book


class BookDTO(BaseDTO):
    """Книга в ответах API: вместе с именем автора и названием категории."""

    id: int
    title: str
    isbn: str
    publication_date: date | None
    available_copies: int
    author_id: int | None
    author_name: str | None
    category_id: int | None
    category_name: str | None

    @classmethod
    def from_entity(cls, book: Book) -> Self:
        return cls(
            id=book.id,
            title=book.title,
            isbn=book.isbn,
            publication_date=book.publication_date,
            available_copies=book.available_copies,
            author_id=book.author.id if book.author else None,
            author_name=book.author.full_name if book.author else None,
            category_id=book.category.id if book.category else None,
            category_name=book.category.name if book.category else None,
        )


class CreateBookDTO(BaseDTO):
    """Данные для создания книги."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "title": "Мастер и Маргарита",
                "isbn": "978-5-17-123458-1",
                "publicationDate": "1967-01-01",
                "availableCopies": 3,
                "authorId": 1,
                "categoryId": 1,
            }
        }
    )

    title: NotBlankStr
    isbn: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=32)
    ]
    publication_date: date
    available_copies: PositiveInt
    author_id: int
    category_id: int


class UpdateBookDTO(CreateBookDTO):
    """Данные для обновления книги. Экземпляров может не остаться: все выданы."""

    available_copies: NonNegativeInt
