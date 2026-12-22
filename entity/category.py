from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.entity.base import Base

if TYPE_CHECKING:
    from app.entity.book import Book


class Category(Base):
    """Категория (жанр) книг."""

    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(String(255), unique=True)
    description: Mapped[str | None] = mapped_column(Text)

    # Одна категория - много книг
    books: Mapped[list[Book]] = relationship(back_populates="category", cascade="all")

    def has_active_loans(self) -> bool:
        """Есть ли у читателей на руках книги этой категории."""
        return any(book.has_active_loans() for book in self.books)
