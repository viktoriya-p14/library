"""Unit-тесты LoanService: правила выдачи и возврата книг."""

from datetime import datetime, timedelta
from unittest.mock import Mock, create_autospec

import pytest

from app.dto import CreateLoanDTO, UpdateLoanDTO
from app.entity import Book, Loan, LoanStatus, User
from app.exception import BadRequestError, ConflictError, NotFoundError
from app.repository import BookRepository, LoanRepository, UserRepository
from app.service.impl import LoanServiceImpl


class TestLoanService:
    @pytest.fixture(autouse=True)
    def set_up(self, book: Book, user: User) -> None:
        self.loan_repository: Mock = create_autospec(LoanRepository, instance=True)
        self.book_repository: Mock = create_autospec(BookRepository, instance=True)
        self.user_repository: Mock = create_autospec(UserRepository, instance=True)
        self.service = LoanServiceImpl(
            self.loan_repository, self.book_repository, self.user_repository
        )
        book.id = user.id = 1
        self.book = book
        self.user = user
        self.book_repository.find_by_id_for_update.return_value = book
        self.user_repository.find_by_id.return_value = user
        self.loan_repository.find_active_loan_by_book_and_user.return_value = None
        self.loan_repository.save.side_effect = lambda loan: loan

    def _active_loan(self, due_date: datetime) -> Loan:
        return Loan(
            book=self.book, user=self.user, due_date=due_date, status=LoanStatus.ACTIVE
        )

    def test_create_should_take_copy_and_set_default_period(self) -> None:
        loan = self.service.create(CreateLoanDTO(book_id=1, user_id=1))

        assert self.book.available_copies == 4
        assert loan.status == LoanStatus.ACTIVE
        assert loan.due_date - loan.loan_date == timedelta(days=14)

    def test_create_when_no_copies_should_raise(self) -> None:
        self.book.available_copies = 0

        with pytest.raises(ConflictError, match="Нет доступных"):
            self.service.create(CreateLoanDTO(book_id=1, user_id=1))
        self.loan_repository.save.assert_not_called()

    def test_create_when_user_already_has_book_should_raise(self) -> None:
        self.loan_repository.find_active_loan_by_book_and_user.return_value = Loan()

        with pytest.raises(ConflictError, match="уже выдана"):
            self.service.create(CreateLoanDTO(book_id=1, user_id=1))
        assert self.book.available_copies == 5

    def test_create_when_user_not_exists_should_raise(self) -> None:
        self.user_repository.find_by_id.return_value = None

        with pytest.raises(BadRequestError, match="Пользователь"):
            self.service.create(CreateLoanDTO(book_id=1, user_id=999))

    def test_create_when_book_not_exists_should_raise(self) -> None:
        self.book_repository.find_by_id_for_update.return_value = None

        with pytest.raises(BadRequestError, match="Книга"):
            self.service.create(CreateLoanDTO(book_id=999, user_id=1))

    def test_return_book_should_close_loan_and_return_copy(self) -> None:
        loan = self._active_loan(datetime.now() + timedelta(days=1))
        self.loan_repository.find_by_id_for_update.return_value = loan

        self.service.return_book(1)

        assert loan.status == LoanStatus.RETURNED
        assert loan.return_date is not None
        assert self.book.available_copies == 6

    def test_return_book_twice_should_raise(self) -> None:
        loan = self._active_loan(datetime.now() + timedelta(days=1))
        self.loan_repository.find_by_id_for_update.return_value = loan
        self.service.return_book(1)

        with pytest.raises(ConflictError, match="уже возвращена"):
            self.service.return_book(1)
        assert self.book.available_copies == 6

    def test_return_book_when_loan_not_exists_should_raise(self) -> None:
        self.loan_repository.find_by_id_for_update.return_value = None

        with pytest.raises(NotFoundError):
            self.service.return_book(999)

    def test_extend_should_change_due_date(self) -> None:
        loan = self._active_loan(datetime.now() - timedelta(days=1))
        self.loan_repository.find_by_id_for_update.return_value = loan
        assert loan.current_status == LoanStatus.OVERDUE

        self.service.extend(
            1, UpdateLoanDTO(due_date=datetime.now() + timedelta(days=7))
        )

        assert loan.current_status == LoanStatus.ACTIVE

    def test_delete_active_loan_should_raise(self) -> None:
        loan = self._active_loan(datetime.now() + timedelta(days=1))
        self.loan_repository.find_by_id.return_value = loan

        with pytest.raises(ConflictError):
            self.service.delete_by_id(1)
        self.loan_repository.delete_by_id.assert_not_called()
