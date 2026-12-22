"""Unit-тесты безопасности: пароли, сессии, проверка входа."""

from datetime import timedelta
from unittest.mock import create_autospec

import pytest

from app.config.security import PasswordEncoder, SessionManager
from app.entity import User
from app.exception import BadCredentialsError
from app.repository import UserRepository
from app.service.authentication_manager import AuthenticationManager
from app.service.custom_user_details_service import CustomUserDetailsService


@pytest.fixture
def encoder() -> PasswordEncoder:
    return PasswordEncoder(rounds=4)  # минимальная сложность, чтобы тесты шли быстро


class TestPasswordEncoder:
    def test_encode_should_hide_password(self, encoder: PasswordEncoder) -> None:
        encoded = encoder.encode("password123")

        assert "password123" not in encoded
        assert encoder.matches("password123", encoded)
        assert not encoder.matches("wrong", encoded)

    def test_encode_should_use_random_salt(self, encoder: PasswordEncoder) -> None:
        assert encoder.encode("password123") != encoder.encode("password123")

    def test_matches_with_too_long_password_should_return_false(
        self, encoder: PasswordEncoder
    ) -> None:
        assert not encoder.matches("a" * 100, encoder.encode("a" * 72))


class TestSessionManager:
    def test_created_session_should_return_user_id(self) -> None:
        manager = SessionManager(timedelta(minutes=30))

        assert manager.get_user_id(manager.create(7)) == 7

    def test_unknown_session_should_return_none(self) -> None:
        assert SessionManager(timedelta(minutes=30)).get_user_id("unknown") is None

    def test_invalidated_session_should_return_none(self) -> None:
        manager = SessionManager(timedelta(minutes=30))
        session_id = manager.create(7)

        manager.invalidate(session_id)

        assert manager.get_user_id(session_id) is None

    def test_expired_session_should_return_none(self) -> None:
        manager = SessionManager(timedelta(seconds=-1))

        assert manager.get_user_id(manager.create(7)) is None


class TestAuthenticationManager:
    @pytest.fixture(autouse=True)
    def set_up(self, user: User, encoder: PasswordEncoder) -> None:
        user.id = 1
        user.password = encoder.encode("password123")
        self.repository = create_autospec(UserRepository, instance=True)
        self.repository.find_by_email.return_value = user
        self.manager = AuthenticationManager(
            CustomUserDetailsService(self.repository), encoder
        )

    def test_correct_password_should_return_details(self) -> None:
        details = self.manager.authenticate("test@library.com", "password123")

        assert details.username == "test@library.com"
        assert details.has_role("USER")
        assert not details.has_role("ADMIN")

    def test_wrong_password_should_raise(self) -> None:
        with pytest.raises(BadCredentialsError):
            self.manager.authenticate("test@library.com", "wrong")

    def test_unknown_email_should_raise(self) -> None:
        self.repository.find_by_email.return_value = None

        with pytest.raises(BadCredentialsError):
            self.manager.authenticate("unknown@library.com", "password123")
