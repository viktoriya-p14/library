from abc import abstractmethod

from app.dto import CreateBookDTO, UpdateBookDTO
from app.entity import Book
from app.service.crud_service import CrudService


class BookService(CrudService[Book]):
    @abstractmethod
    def create(self, dto: CreateBookDTO) -> Book: ...

    @abstractmethod
    def update(self, book_id: int, dto: UpdateBookDTO) -> Book: ...

    @abstractmethod
    def find_by_title_containing(self, title: str) -> list[Book]: ...

    @abstractmethod
    def find_by_author_id(self, author_id: int) -> list[Book]: ...

    @abstractmethod
    def find_by_category_id(self, category_id: int) -> list[Book]: ...

    @abstractmethod
    def find_by_isbn(self, isbn: str) -> Book | None: ...

    @abstractmethod
    def find_available_books(self) -> list[Book]: ...

    @abstractmethod
    def find_overdue_books(self) -> list[Book]: ...
