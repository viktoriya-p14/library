"""Реализации сервисов."""

from app.service.impl.author_service_impl import AuthorServiceImpl
from app.service.impl.book_service_impl import BookServiceImpl
from app.service.impl.category_service_impl import CategoryServiceImpl
from app.service.impl.loan_service_impl import LoanServiceImpl
from app.service.impl.user_service_impl import UserServiceImpl

__all__ = [
    "AuthorServiceImpl",
    "BookServiceImpl",
    "CategoryServiceImpl",
    "LoanServiceImpl",
    "UserServiceImpl",
]
