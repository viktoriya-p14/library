from sqlalchemy import func, or_, select

from app.entity import Author, Book
from app.repository.base_repository import BaseRepository


class AuthorRepository(BaseRepository[Author]):
    entity_class = Author

    def find_by_first_name_or_last_name(self, name: str) -> list[Author]:
        """Поиск по части имени или фамилии без учёта регистра."""
        return self._fetch_all(
            select(Author).where(
                or_(
                    Author.first_name.icontains(name, autoescape=True),
                    Author.last_name.icontains(name, autoescape=True),
                )
            )
        )

    def find_by_last_name_containing_ignore_case(self, last_name: str) -> list[Author]:
        return self._fetch_all(
            select(Author).where(Author.last_name.icontains(last_name, autoescape=True))
        )

    def find_authors_with_books(self) -> list[Author]:
        """Авторы, у которых есть хотя бы одна книга."""
        return self._fetch_all(select(Author).where(Author.books.any()))

    def count_books_by_author_id(self, author_id: int) -> int:
        query = select(func.count(Book.id)).where(Book.author_id == author_id)
        return self._session.scalar(query) or 0
