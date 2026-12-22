from app.config.security import PasswordEncoder, UserDetails
from app.exception import BadCredentialsError
from app.service.custom_user_details_service import CustomUserDetailsService


class AuthenticationManager:
    """Проверяет email и пароль пользователя."""

    def __init__(
        self,
        user_details_service: CustomUserDetailsService,
        password_encoder: PasswordEncoder,
    ) -> None:
        self._user_details_service = user_details_service
        self._password_encoder = password_encoder

    def authenticate(self, email: str, password: str) -> UserDetails:
        """Вернуть данные пользователя или выбросить BadCredentialsError.

        Ответ одинаков для неизвестного email и неверного пароля,
        чтобы по нему нельзя было узнать, кто зарегистрирован.
        """
        details = self._user_details_service.load_user_by_username(email)
        if details is None or not self._password_encoder.matches(
            password, details.password
        ):
            raise BadCredentialsError
        return details
