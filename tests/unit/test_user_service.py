"""Unit-тесты UserService: репозиторий и шифрование заменены моками."""

from unittest.mock import Mock, create_autospec

import pytest

from app.config.security import PasswordEncoder
from app.dto import CreateUserDTO, UpdateUserDTO
from app.entity import User
from app.exception import ConflictError
from app.repository import UserRepository
from app.service.impl import UserServiceImpl


class TestUserService:
    @pytest.fixture(autouse=True)
    def set_up(self, user: User) -> None:
        self.user_repository: Mock = create_autospec(UserRepository, instance=True)
        self.password_encoder: Mock = create_autospec(PasswordEncoder, instance=True)
        self.service = UserServiceImpl(self.user_repository, self.password_encoder)
        self.user_repository.save.side_effect = lambda saved: saved
        self.password_encoder.encode.return_value = "encodedPassword"
        self.user = user

    def test_save_new_user_should_encode_password(self) -> None:
        result = self.service.save(self.user)

        self.password_encoder.encode.assert_called_once_with("password123")
        self.user_repository.save.assert_called_once_with(self.user)
        assert result.password == "encodedPassword"

    def test_save_existing_user_should_not_encode_password_again(self) -> None:
        self.user.id = 1

        self.service.save(self.user)

        self.password_encoder.encode.assert_not_called()

    def test_create_when_email_is_taken_should_raise(self) -> None:
        self.user_repository.exists_by_email.return_value = True
        dto = CreateUserDTO(
            email="test@library.com",
            password="password123",
            first_name="А",
            last_name="Б",
        )

        with pytest.raises(ConflictError):
            self.service.create(dto)
        self.user_repository.save.assert_not_called()

    def test_update_without_password_should_keep_old_one(self) -> None:
        self.user.id = 1
        self.user_repository.find_by_id.return_value = self.user

        updated = self.service.update(
            1,
            UpdateUserDTO(
                email="test@library.com", first_name="Новое", last_name="Имя"
            ),
        )

        assert updated.first_name == "Новое"
        assert updated.password == "password123"
        self.password_encoder.encode.assert_not_called()

    def test_find_by_email_when_user_exists_should_return_user(self) -> None:
        self.user_repository.find_by_email.return_value = self.user

        assert self.service.find_by_email("Test@Library.com") is self.user
        self.user_repository.find_by_email.assert_called_once_with("test@library.com")

    def test_find_by_email_when_user_not_exists_should_return_none(self) -> None:
        self.user_repository.find_by_email.return_value = None

        assert self.service.find_by_email("nonexistent@library.com") is None
