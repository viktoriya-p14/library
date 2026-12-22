"""Бизнес-логика: интерфейсы сервисов. Реализации находятся в пакете impl."""

from app.service.author_service import AuthorService
from app.service.book_service import BookService
from app.service.category_service import CategoryService
from app.service.crud_service import CrudService
from app.service.loan_service import LoanService
from app.service.user_service import UserService

__all__ = [
    "AuthorService",
    "BookService",
    "CategoryService",
    "CrudService",
    "LoanService",
    "UserService",
]
