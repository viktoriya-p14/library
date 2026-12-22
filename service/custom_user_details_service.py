from app.config.security import UserDetails
from app.entity import User
from app.repository import UserRepository


class CustomUserDetailsService:
    """Загружает пользователей из базы данных для системы безопасности."""

    DEFAULT_AUTHORITIES = frozenset({"ROLE_USER"})

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repository = user_repository

    def load_user_by_username(self, email: str) -> UserDetails | None:
        return self._to_details(self._user_repository.find_by_email(email))

    def load_user_by_id(self, user_id: int) -> UserDetails | None:
        return self._to_details(self._user_repository.find_by_id(user_id))

    def _to_details(self, user: User | None) -> UserDetails | None:
        if user is None:
            return None
        return UserDetails(
            user_id=user.id,
            username=user.email,
            password=user.password,
            authorities=self.DEFAULT_AUTHORITIES,
        )
