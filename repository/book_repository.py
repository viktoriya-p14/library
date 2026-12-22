from datetime import datetime

from sqlalchemy import select

from app.entity import Author, Book, Loan, LoanStatus
from app.repository.base_repository import BaseRepository


class BookRepository(BaseRepository[Book]):
    entity_class = Book

    def find_by_title_containing_ignore_case(self, title: str) -> list[Book]:
        """Поиск по названию (частичное совпадение, без учёта регистра)."""
        return self._fetch_all(
            select(Book).where(Book.title.icontains(title, autoescape=True))
        )

    def find_by_isbn(self, isbn: str) -> Book | None:
        return self._fetch_one(select(Book).where(Book.isbn == isbn))

    def find_by_author_id(self, author_id: int) -> list[Book]:
        return self._fetch_all(select(Book).where(Book.author_id == author_id))

    def find_by_category_id(self, category_id: int) -> list[Book]:
        return self._fetch_all(select(Book).where(Book.category_id == category_id))

    def find_by_available_copies_greater_than(self, copies: int) -> list[Book]:
        return self._fetch_all(select(Book).where(Book.available_copies > copies))

    def find_by_title_and_author(self, title: str, author_last_name: str) -> list[Book]:
        """Поиск одновременно по части названия и фамилии автора."""
        return self._fetch_all(
            select(Book)
            .join(Book.author)
            .where(
                Book.title.contains(title, autoescape=True),
                Author.last_name == author_last_name,
            )
        )

    def find_overdue_books(self) -> list[Book]:
        """Книги, срок возврата которых истёк."""
        return self._fetch_all(
            select(Book).where(
                Book.loans.any(
                    (Loan.due_date < datetime.now())
                    & (Loan.status == LoanStatus.ACTIVE)
                )
            )
        )
