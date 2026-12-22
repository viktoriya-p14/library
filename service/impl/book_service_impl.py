from app.dto import CreateBookDTO, UpdateBookDTO
from app.entity import Book
from app.exception import BadRequestError, ConflictError
from app.repository import AuthorRepository, BookRepository, CategoryRepository
from app.service.book_service import BookService
from app.service.impl.crud_service_impl import CrudServiceImpl


class BookServiceImpl(CrudServiceImpl[Book, BookRepository], BookService):
    not_found_message = "Книга не найдена"

    def __init__(
        self,
        book_repository: BookRepository,
        author_repository: AuthorRepository,
        category_repository: CategoryRepository,
    ) -> None:
        super().__init__(book_repository)
        self._author_repository = author_repository
        self._category_repository = category_repository

    def create(self, dto: CreateBookDTO) -> Book:
        book = Book()
        self._fill(book, dto)
        return self.save(book)

    def update(self, book_id: int, dto: UpdateBookDTO) -> Book:
        book = self.get_by_id(book_id)
        self._fill(book, dto)
        return self.save(book)

    def find_by_title_containing(self, title: str) -> list[Book]:
        return self._repository.find_by_title_containing_ignore_case(title)

    def find_by_author_id(self, author_id: int) -> list[Book]:
        return self._repository.find_by_author_id(author_id)

    def find_by_category_id(self, category_id: int) -> list[Book]:
        return self._repository.find_by_category_id(category_id)

    def find_by_isbn(self, isbn: str) -> Book | None:
        return self._repository.find_by_isbn(isbn)

    def find_available_books(self) -> list[Book]:
        return self._repository.find_by_available_copies_greater_than(0)

    def find_overdue_books(self) -> list[Book]:
        return self._repository.find_overdue_books()

    def _fill(self, book: Book, dto: CreateBookDTO) -> None:
        """Проверить данные из DTO и перенести их в сущность."""
        same_isbn = self.find_by_isbn(dto.isbn)
        if same_isbn is not None and same_isbn.id != book.id:
            raise ConflictError("Книга с таким ISBN уже существует")
        author = self._author_repository.find_by_id(dto.author_id)
        if author is None:
            raise BadRequestError("Автор с указанным ID не найден")
        category = self._category_repository.find_by_id(dto.category_id)
        if category is None:
            raise BadRequestError("Категория с указанным ID не найдена")

        book.title = dto.title
        book.isbn = dto.isbn
        book.publication_date = dto.publication_date
        book.available_copies = dto.available_copies
        book.author = author
        book.category = category

    def _check_can_delete(self, book: Book) -> None:
        if book.has_active_loans():
            raise ConflictError("Нельзя удалить книгу: она выдана читателю")
