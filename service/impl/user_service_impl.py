from app.config.security import PasswordEncoder
from app.dto import CreateUserDTO, UpdateUserDTO
from app.entity import User
from app.exception import ConflictError
from app.repository import UserRepository
from app.service.impl.crud_service_impl import CrudServiceImpl
from app.service.user_service import UserService


class UserServiceImpl(CrudServiceImpl[User, UserRepository], UserService):
    not_found_message = "Пользователь не найден"

    def __init__(
        self, user_repository: UserRepository, password_encoder: PasswordEncoder
    ) -> None:
        super().__init__(user_repository)
        self._password_encoder = password_encoder

    def save(self, user: User) -> User:
        """Сохранить пользователя. У нового пользователя пароль хешируется."""
        if user.id is None:
            user.password = self._password_encoder.encode(user.password)
        return super().save(user)

    def create(self, dto: CreateUserDTO) -> User:
        self._check_email_is_free(dto.email)
        return self.save(User(**dto.model_dump()))

    def update(self, user_id: int, dto: UpdateUserDTO) -> User:
        user = self.get_by_id(user_id)
        if dto.email != user.email:
            self._check_email_is_free(dto.email)
        user.email = dto.email
        user.first_name = dto.first_name
        user.last_name = dto.last_name
        if dto.password is not None:
            user.password = self._password_encoder.encode(dto.password)
        return self.save(user)

    def find_by_email(self, email: str) -> User | None:
        return self._repository.find_by_email(email.lower())

    def _check_email_is_free(self, email: str) -> None:
        if self._repository.exists_by_email(email):
            raise ConflictError("Пользователь с таким email уже существует")

    def _check_can_delete(self, user: User) -> None:
        if user.has_active_loans():
            raise ConflictError("Нельзя удалить пользователя: он не вернул книги")
