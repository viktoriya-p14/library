"""Общие фикстуры. Тесты работают на отдельной базе SQLite в памяти."""

from collections.abc import Iterator
from datetime import date

import pytest
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.config.database import Database
from app.entity import Author, Book, Category, User


@pytest.fixture
def session() -> Iterator[Session]:
    """Чистая база данных для каждого теста."""
    test_database = Database(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    test_database.create_tables()
    with test_database.create_session() as db_session:
        yield db_session
    test_database.engine.dispose()


@pytest.fixture
def author() -> Author:
    return Author(first_name="Лев", last_name="Толстой")


@pytest.fixture
def category() -> Category:
    return Category(name="Художественная литература", description="Романы")


@pytest.fixture
def book(author: Author, category: Category) -> Book:
    return Book(
        title="Война и мир",
        isbn="978-5-17-123456-7",
        publication_date=date(1869, 1, 1),
        available_copies=5,
        author=author,
        category=category,
    )


@pytest.fixture
def user() -> User:
    return User(
        email="test@library.com",
        password="password123",
        first_name="Тест",
        last_name="Пользователь",
    )
