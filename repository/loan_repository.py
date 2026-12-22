from datetime import datetime

from sqlalchemy import select

from app.entity import Loan, LoanStatus
from app.repository.base_repository import BaseRepository


class LoanRepository(BaseRepository[Loan]):
    entity_class = Loan

    def find_by_user_id(self, user_id: int) -> list[Loan]:
        return self._fetch_all(select(Loan).where(Loan.user_id == user_id))

    def find_by_user_id_and_status(
        self, user_id: int, status: LoanStatus
    ) -> list[Loan]:
        return self._fetch_all(
            select(Loan).where(Loan.user_id == user_id, Loan.status == status)
        )

    def find_by_book_id(self, book_id: int) -> list[Loan]:
        return self._fetch_all(select(Loan).where(Loan.book_id == book_id))

    def find_overdue_loans(self, current_date: datetime) -> list[Loan]:
        return self._fetch_all(
            select(Loan).where(
                Loan.due_date < current_date, Loan.status == LoanStatus.ACTIVE
            )
        )

    def find_by_status(self, status: LoanStatus) -> list[Loan]:
        return self._fetch_all(select(Loan).where(Loan.status == status))

    def find_active_loan_by_book_and_user(
        self, book_id: int, user_id: int
    ) -> Loan | None:
        """Активная выдача конкретной книги конкретному пользователю."""
        return self._fetch_one(
            select(Loan).where(
                Loan.book_id == book_id,
                Loan.user_id == user_id,
                Loan.status == LoanStatus.ACTIVE,
            )
        )
