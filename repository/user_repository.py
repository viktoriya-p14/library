from sqlalchemy import or_, select

from app.entity import Loan, LoanStatus, User
from app.repository.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    entity_class = User

    def find_by_email(self, email: str) -> User | None:
        return self._fetch_one(select(User).where(User.email == email))

    def find_by_first_name_or_last_name(self, name: str) -> list[User]:
        """Поиск по части имени или фамилии без учёта регистра."""
        return self._fetch_all(
            select(User).where(
                or_(
                    User.first_name.icontains(name, autoescape=True),
                    User.last_name.icontains(name, autoescape=True),
                )
            )
        )

    def exists_by_email(self, email: str) -> bool:
        return self.find_by_email(email) is not None

    def find_users_with_active_loans(self) -> list[User]:
        """Пользователи, у которых есть невозвращённые книги."""
        return self._fetch_all(
            select(User).where(User.loans.any(Loan.status == LoanStatus.ACTIVE))
        )
