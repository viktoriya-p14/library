from datetime import datetime, timedelta

from app.dto import CreateLoanDTO, UpdateLoanDTO
from app.entity import Loan, LoanStatus
from app.exception import BadRequestError, ConflictError, NotFoundError
from app.repository import BookRepository, LoanRepository, UserRepository
from app.service.impl.crud_service_impl import CrudServiceImpl
from app.service.loan_service import LoanService


class LoanServiceImpl(CrudServiceImpl[Loan, LoanRepository], LoanService):
    not_found_message = "Выдача не найдена"
    DEFAULT_PERIOD = timedelta(days=14)

    def __init__(
        self,
        loan_repository: LoanRepository,
        book_repository: BookRepository,
        user_repository: UserRepository,
    ) -> None:
        super().__init__(loan_repository)
        self._book_repository = book_repository
        self._user_repository = user_repository

    def create(self, dto: CreateLoanDTO) -> Loan:
        user = self._user_repository.find_by_id(dto.user_id)
        if user is None:
            raise BadRequestError("Пользователь с указанным ID не найден")
        book = self._book_repository.find_by_id_for_update(dto.book_id)
        if book is None:
            raise BadRequestError("Книга с указанным ID не найдена")
        if self._repository.find_active_loan_by_book_and_user(book.id, user.id):
            raise ConflictError("Эта книга уже выдана пользователю")
        if not book.is_available():
            raise ConflictError("Нет доступных экземпляров книги")

        now = datetime.now()
        book.take_copy()
        loan = Loan(
            book=book,
            user=user,
            loan_date=now,
            due_date=dto.due_date or now + self.DEFAULT_PERIOD,
            status=LoanStatus.ACTIVE,
        )
        return self.save(loan)

    def extend(self, loan_id: int, dto: UpdateLoanDTO) -> Loan:
        loan = self._get_active_for_update(loan_id)
        loan.due_date = dto.due_date
        return self.save(loan)

    def return_book(self, loan_id: int) -> Loan:
        loan = self._get_active_for_update(loan_id)
        # Блокируем и книгу: число экземпляров может менять параллельная выдача
        self._book_repository.find_by_id_for_update(loan.book_id)
        loan.close()
        return self.save(loan)

    def find_by_user_id(self, user_id: int) -> list[Loan]:
        return self._repository.find_by_user_id(user_id)

    def find_active_loans(self) -> list[Loan]:
        return self._repository.find_by_status(LoanStatus.ACTIVE)

    def find_overdue_loans(self) -> list[Loan]:
        return self._repository.find_overdue_loans(datetime.now())

    def _get_active_for_update(self, loan_id: int) -> Loan:
        loan = self._repository.find_by_id_for_update(loan_id)
        if loan is None:
            raise NotFoundError(self.not_found_message)
        if not loan.is_active():
            raise ConflictError("Книга уже возвращена")
        return loan

    def _check_can_delete(self, loan: Loan) -> None:
        if loan.is_active():
            raise ConflictError("Нельзя удалить выдачу: книга ещё не возвращена")
