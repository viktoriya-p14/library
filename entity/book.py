from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.entity.base import Base

if TYPE_CHECKING:
    from app.entity.author import Author
    from app.entity.category import Category
    from app.entity.loan import Loan


class Book(Base):
    """Книга в фонде библиотеки."""

    __tablename__ = "books"

    title: Mapped[str] = mapped_column(String(255))
    isbn: Mapped[str] = mapped_column(String(32), unique=True)
    publication_date: Mapped[date | None]
    available_copies: Mapped[int] = mapped_column(default=0)
    author_id: Mapped[int | None] = mapped_column(ForeignKey("authors.id"))
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))

    # Много книг - один автор / одна категория. Загружаются вместе с книгой (JOIN)
    author: Mapped[Author | None] = relationship(back_populates="books", lazy="joined")
    category: Mapped[Category | None] = relationship(
        back_populates="books", lazy="joined"
    )
    loans: Mapped[list[Loan]] = relationship(back_populates="book", cascade="all")

    def is_available(self) -> bool:
        return self.available_copies > 0

    def take_copy(self) -> None:
        """Забрать один экземпляр из фонда."""
        if not self.is_available():
            raise ValueError("Нет доступных экземпляров")
        self.available_copies -= 1

    def return_copy(self) -> None:
        """Вернуть один экземпляр в фонд."""
        self.available_copies += 1

    def has_active_loans(self) -> bool:
        return any(loan.is_active() for loan in self.loans)
