"""Репозитории: единственный слой, который обращается к базе данных."""

from app.repository.author_repository import AuthorRepository
from app.repository.base_repository import BaseRepository
from app.repository.book_repository import BookRepository
from app.repository.category_repository import CategoryRepository
from app.repository.loan_repository import LoanRepository
from app.repository.user_repository import UserRepository

__all__ = [
    "AuthorRepository",
    "BaseRepository",
    "BookRepository",
    "CategoryRepository",
    "LoanRepository",
    "UserRepository",
]
