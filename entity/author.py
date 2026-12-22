from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.entity.base import Base

if TYPE_CHECKING:
    from app.entity.book import Book


class Author(Base):
    """Автор книги."""

    __tablename__ = "authors"

    first_name: Mapped[str] = mapped_column(String(255))
    last_name: Mapped[str] = mapped_column(String(255))
    birth_date: Mapped[date | None]
    biography: Mapped[str | None] = mapped_column(Text)

    # Один автор - много книг; при удалении автора удаляются и его книги
    books: Mapped[list[Book]] = relationship(back_populates="author", cascade="all")

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def has_active_loans(self) -> bool:
        """Есть ли у читателей на руках книги этого автора."""
        return any(book.has_active_loans() for book in self.books)
