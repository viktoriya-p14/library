from abc import abstractmethod

from app.dto import CreateLoanDTO, UpdateLoanDTO
from app.entity import Loan
from app.service.crud_service import CrudService


class LoanService(CrudService[Loan]):
    @abstractmethod
    def create(self, dto: CreateLoanDTO) -> Loan:
        """Выдать книгу читателю."""

    @abstractmethod
    def extend(self, loan_id: int, dto: UpdateLoanDTO) -> Loan:
        """Продлить срок возврата."""

    @abstractmethod
    def return_book(self, loan_id: int) -> Loan:
        """Оформить возврат книги."""

    @abstractmethod
    def find_by_user_id(self, user_id: int) -> list[Loan]: ...

    @abstractmethod
    def find_active_loans(self) -> list[Loan]: ...

    @abstractmethod
    def find_overdue_loans(self) -> list[Loan]: ...
