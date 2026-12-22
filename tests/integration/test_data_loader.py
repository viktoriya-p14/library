"""Тест загрузки начальных данных."""

from sqlalchemy.orm import Session

from app.config.data_loader import DataLoader
from app.config.security import PasswordEncoder
from app.repository import BookRepository, UserRepository


def test_run_twice_should_load_data_once(session: Session) -> None:
    encoder = PasswordEncoder(rounds=4)

    DataLoader(session, encoder).run()
    DataLoader(session, encoder).run()

    assert BookRepository(session).count() == 2
    admin = UserRepository(session).find_by_email("admin@library.com")
    assert encoder.matches("password123", admin.password)
