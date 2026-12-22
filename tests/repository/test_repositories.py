"""Тесты репозиториев на настоящей базе данных (SQLite в памяти)."""

from datetime import datetime, timedelta

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.entity import Author, Book, Category, Loan, LoanStatus, User
from app.repository import (
    AuthorRepository,
    BookRepository,
    CategoryRepository,
    LoanRepository,
    UserRepository,
)


@pytest.fixture
def saved_book(session: Session, book: Book) -> Book:
    return BookRepository(session).save(book)


@pytest.fixture
def overdue_loan(session: Session, saved_book: Book, user: User) -> Loan:
    return LoanRepository(session).save(
        Loan(book=saved_book, user=user, due_date=datetime.now() - timedelta(days=1))
    )


class TestBookRepository:
    @pytest.fixture(autouse=True)
    def set_up(self, session: Session, saved_book: Book) -> None:
        self.repository = BookRepository(session)
        self.book = saved_book

    def test_save_should_generate_id(self) -> None:
        assert self.book.id is not None
        assert self.repository.find_by_id(self.book.id) is self.book
        assert self.repository.count() == 1

    def test_find_by_title_should_ignore_case(self) -> None:
        assert self.repository.find_by_title_containing_ignore_case("ВОЙНА") == [
            self.book
        ]
        assert (
            self.repository.find_by_title_containing_ignore_case("преступление") == []
        )

    def test_find_by_title_should_treat_percent_as_text(self) -> None:
        assert self.repository.find_by_title_containing_ignore_case("%") == []

    def test_find_by_isbn(self) -> None:
        assert self.repository.find_by_isbn("978-5-17-123456-7") is self.book
        assert self.repository.find_by_isbn("000") is None

    def test_find_by_author_and_category(self) -> None:
        assert self.repository.find_by_author_id(self.book.author.id) == [self.book]
        assert self.repository.find_by_category_id(self.book.category.id) == [self.book]

    def test_find_by_title_and_author(self) -> None:
        assert self.repository.find_by_title_and_author("мир", "Толстой") == [self.book]
        assert self.repository.find_by_title_and_author("мир", "Пушкин") == []

    def test_find_available_should_skip_books_without_copies(self) -> None:
        assert self.repository.find_by_available_copies_greater_than(0) == [self.book]
        self.book.available_copies = 0
        self.repository.save(self.book)
        assert self.repository.find_by_available_copies_greater_than(0) == []

    def test_find_overdue_books(self, overdue_loan: Loan) -> None:
        assert self.repository.find_overdue_books() == [self.book]

    def test_duplicate_isbn_should_be_rejected(self) -> None:
        with pytest.raises(IntegrityError):
            self.repository.save(
                Book(title="Копия", isbn=self.book.isbn, available_copies=1)
            )
        assert self.repository.count() == 1

    def test_delete_by_id(self) -> None:
        self.repository.delete_by_id(self.book.id)
        assert self.repository.find_all() == []


class TestAuthorRepository:
    def test_find_by_name(self, session: Session, author: Author) -> None:
        repository = AuthorRepository(session)
        repository.save(author)

        assert repository.find_by_first_name_or_last_name("лев") == [author]
        assert repository.find_by_first_name_or_last_name("толст") == [author]
        assert repository.find_by_last_name_containing_ignore_case("лев") == []

    def test_books_of_author(self, session: Session, saved_book: Book) -> None:
        repository = AuthorRepository(session)
        repository.save(Author(first_name="Антон", last_name="Чехов"))

        assert repository.find_authors_with_books() == [saved_book.author]
        assert repository.count_books_by_author_id(saved_book.author.id) == 1

    def test_delete_author_should_delete_books(
        self, session: Session, saved_book: Book
    ) -> None:
        AuthorRepository(session).delete_by_id(saved_book.author.id)

        assert BookRepository(session).count() == 0


class TestCategoryRepository:
    def test_search(self, session: Session, category: Category) -> None:
        repository = CategoryRepository(session)
        repository.save(category)

        assert repository.find_by_name("Художественная литература") is category
        assert repository.find_by_name_containing_ignore_case("ЛИТЕРАТУРА") == [
            category
        ]
        assert repository.exists_by_name("Художественная литература")
        assert not repository.exists_by_name("История")


class TestUserRepository:
    def test_search(self, session: Session, user: User) -> None:
        repository = UserRepository(session)
        repository.save(user)

        assert repository.find_by_email("test@library.com") is user
        assert repository.exists_by_email("test@library.com")
        assert not repository.exists_by_email("nobody@library.com")
        assert repository.find_by_first_name_or_last_name("тест") == [user]
        assert user.created_at is not None

    def test_find_users_with_active_loans(
        self, session: Session, overdue_loan: Loan
    ) -> None:
        assert UserRepository(session).find_users_with_active_loans() == [
            overdue_loan.user
        ]


class TestLoanRepository:
    def test_active_and_overdue(self, session: Session, overdue_loan: Loan) -> None:
        repository = LoanRepository(session)
        book_id, user_id = overdue_loan.book_id, overdue_loan.user_id

        assert repository.find_by_user_id(user_id) == [overdue_loan]
        assert repository.find_by_book_id(book_id) == [overdue_loan]
        assert repository.find_overdue_loans(datetime.now()) == [overdue_loan]
        assert (
            repository.find_active_loan_by_book_and_user(book_id, user_id)
            is overdue_loan
        )

    def test_returned_loan_should_not_be_active(
        self, session: Session, overdue_loan: Loan
    ) -> None:
        repository = LoanRepository(session)
        overdue_loan.close()
        repository.save(overdue_loan)

        assert repository.find_by_status(LoanStatus.RETURNED) == [overdue_loan]
        assert (
            repository.find_by_user_id_and_status(
                overdue_loan.user_id, LoanStatus.ACTIVE
            )
            == []
        )
        assert repository.find_overdue_loans(datetime.now()) == []
