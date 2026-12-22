"""Unit-тесты BookService: репозитории заменены моками."""

from datetime import date, datetime, timedelta
from unittest.mock import Mock, create_autospec

import pytest

from app.dto import CreateBookDTO, UpdateBookDTO
from app.entity import Author, Book, Category, Loan, LoanStatus
from app.exception import BadRequestError, ConflictError, NotFoundError
from app.repository import AuthorRepository, BookRepository, CategoryRepository
from app.service.impl import BookServiceImpl

BOOK_DATA = {
    "title": "Война и мир",
    "isbn": "978-5-17-123456-7",
    "publication_date": date(1869, 1, 1),
    "available_copies": 5,
    "author_id": 1,
    "category_id": 1,
}


class TestBookService:
    @pytest.fixture(autouse=True)
    def set_up(self, book: Book, author: Author, category: Category) -> None:
        self.book_repository: Mock = create_autospec(BookRepository, instance=True)
        self.author_repository: Mock = create_autospec(AuthorRepository, instance=True)
        self.category_repository: Mock = create_autospec(
            CategoryRepository, instance=True
        )
        self.service = BookServiceImpl(
            self.book_repository, self.author_repository, self.category_repository
        )
        book.id = author.id = category.id = 1
        self.book = book
        self.author = author
        self.category = category

    def test_find_all_should_return_all_books(self) -> None:
        self.book_repository.find_all.return_value = [self.book]

        books = self.service.find_all()

        assert [book.title for book in books] == ["Война и мир"]
        self.book_repository.find_all.assert_called_once_with()

    def test_find_by_id_when_book_exists_should_return_book(self) -> None:
        self.book_repository.find_by_id.return_value = self.book

        assert self.service.find_by_id(1) is self.book
        self.book_repository.find_by_id.assert_called_once_with(1)

    def test_find_by_id_when_book_not_exists_should_return_none(self) -> None:
        self.book_repository.find_by_id.return_value = None

        assert self.service.find_by_id(999) is None

    def test_get_by_id_when_book_not_exists_should_raise(self) -> None:
        self.book_repository.find_by_id.return_value = None

        with pytest.raises(NotFoundError, match="Книга не найдена"):
            self.service.get_by_id(999)

    def test_save_should_return_saved_book(self) -> None:
        self.book_repository.save.return_value = self.book

        assert self.service.save(self.book).title == "Война и мир"
        self.book_repository.save.assert_called_once_with(self.book)

    def test_create_should_link_author_and_category(self) -> None:
        self.book_repository.find_by_isbn.return_value = None
        self.author_repository.find_by_id.return_value = self.author
        self.category_repository.find_by_id.return_value = self.category
        self.book_repository.save.side_effect = lambda book: book

        created = self.service.create(CreateBookDTO(**BOOK_DATA))

        assert created.title == "Война и мир"
        assert created.author is self.author
        assert created.category is self.category

    def test_create_when_author_not_exists_should_raise(self) -> None:
        self.book_repository.find_by_isbn.return_value = None
        self.author_repository.find_by_id.return_value = None

        with pytest.raises(BadRequestError, match="Автор"):
            self.service.create(CreateBookDTO(**BOOK_DATA))
        self.book_repository.save.assert_not_called()

    def test_create_when_category_not_exists_should_raise(self) -> None:
        self.book_repository.find_by_isbn.return_value = None
        self.author_repository.find_by_id.return_value = self.author
        self.category_repository.find_by_id.return_value = None

        with pytest.raises(BadRequestError, match="Категория"):
            self.service.create(CreateBookDTO(**BOOK_DATA))
        self.book_repository.save.assert_not_called()

    def test_create_when_isbn_is_taken_should_raise(self) -> None:
        self.book_repository.find_by_isbn.return_value = self.book

        with pytest.raises(ConflictError, match="ISBN"):
            self.service.create(CreateBookDTO(**BOOK_DATA))
        self.book_repository.save.assert_not_called()

    def test_update_with_same_isbn_should_change_book(self) -> None:
        self.book_repository.find_by_id.return_value = self.book
        self.book_repository.find_by_isbn.return_value = self.book
        self.author_repository.find_by_id.return_value = self.author
        self.category_repository.find_by_id.return_value = self.category
        self.book_repository.save.side_effect = lambda book: book

        updated = self.service.update(
            1, UpdateBookDTO(**BOOK_DATA | {"title": "Новое название"})
        )

        assert updated is self.book
        assert updated.title == "Новое название"

    def test_delete_by_id_should_call_repository(self) -> None:
        self.book_repository.find_by_id.return_value = self.book

        self.service.delete_by_id(1)

        self.book_repository.delete_by_id.assert_called_once_with(1)

    def test_delete_by_id_when_book_is_on_loan_should_raise(self) -> None:
        self.book.loans.append(
            Loan(due_date=datetime.now() + timedelta(days=1), status=LoanStatus.ACTIVE)
        )
        self.book_repository.find_by_id.return_value = self.book

        with pytest.raises(ConflictError):
            self.service.delete_by_id(1)
        self.book_repository.delete_by_id.assert_not_called()

    def test_find_by_title_containing_should_return_matching_books(self) -> None:
        search = self.book_repository.find_by_title_containing_ignore_case
        search.return_value = [self.book]

        assert self.service.find_by_title_containing("война") == [self.book]
        search.assert_called_once_with("война")

    def test_find_by_author_id_should_return_books_by_author(self) -> None:
        self.book_repository.find_by_author_id.return_value = [self.book]

        assert self.service.find_by_author_id(1) == [self.book]
        self.book_repository.find_by_author_id.assert_called_once_with(1)

    def test_find_available_books_should_ask_for_positive_copies(self) -> None:
        search = self.book_repository.find_by_available_copies_greater_than
        search.return_value = [self.book]

        assert self.service.find_available_books() == [self.book]
        search.assert_called_once_with(0)
