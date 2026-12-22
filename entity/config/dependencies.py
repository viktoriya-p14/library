"""Внедрение зависимостей (аналог @Autowired).

Функции собирают цепочку "сессия БД -> репозиторий -> сервис",
а FastAPI вызывает их для каждого запроса.
"""

from datetime import timedelta
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.config.database import get_session
from app.config.security import PasswordEncoder, SessionManager, UserDetails
from app.config.settings import get_settings
from app.exception import AccessDeniedError, NotAuthenticatedError
from app.repository import (
    AuthorRepository,
    BookRepository,
    CategoryRepository,
    LoanRepository,
    UserRepository,
)
from app.service import (
    AuthorService,
    BookService,
    CategoryService,
    LoanService,
    UserService,
)
from app.service.authentication_manager import AuthenticationManager
from app.service.custom_user_details_service import CustomUserDetailsService
from app.service.impl import (
    AuthorServiceImpl,
    BookServiceImpl,
    CategoryServiceImpl,
    LoanServiceImpl,
    UserServiceImpl,
)

# Один экземпляр на всё приложение
password_encoder = PasswordEncoder()
session_manager = SessionManager(
    timedelta(minutes=get_settings().session_lifetime_minutes)
)

SessionDep = Annotated[Session, Depends(get_session)]


def get_book_service(session: SessionDep) -> BookService:
    return BookServiceImpl(
        BookRepository(session), AuthorRepository(session), CategoryRepository(session)
    )


def get_author_service(session: SessionDep) -> AuthorService:
    return AuthorServiceImpl(AuthorRepository(session))


def get_category_service(session: SessionDep) -> CategoryService:
    return CategoryServiceImpl(CategoryRepository(session))


def get_user_service(session: SessionDep) -> UserService:
    return UserServiceImpl(UserRepository(session), password_encoder)


def get_loan_service(session: SessionDep) -> LoanService:
    return LoanServiceImpl(
        LoanRepository(session), BookRepository(session), UserRepository(session)
    )


def get_user_details_service(session: SessionDep) -> CustomUserDetailsService:
    return CustomUserDetailsService(UserRepository(session))


UserDetailsServiceDep = Annotated[
    CustomUserDetailsService, Depends(get_user_details_service)
]


def get_authentication_manager(service: UserDetailsServiceDep) -> AuthenticationManager:
    return AuthenticationManager(service, password_encoder)


class RoleRequired:
    """Защита эндпоинтов (аналог hasRole): пропускает вошедших с нужной ролью."""

    def __init__(self, role: str) -> None:
        self._role = role

    def __call__(self, request: Request, service: UserDetailsServiceDep) -> UserDetails:
        session_id = request.cookies.get(get_settings().session_cookie, "")
        user_id = session_manager.get_user_id(session_id)
        details = service.load_user_by_id(user_id) if user_id is not None else None
        if details is None:
            raise NotAuthenticatedError
        if not details.has_role(self._role):
            raise AccessDeniedError
        return details


AuthorServiceDep = Annotated[AuthorService, Depends(get_author_service)]
BookServiceDep = Annotated[BookService, Depends(get_book_service)]
CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]
LoanServiceDep = Annotated[LoanService, Depends(get_loan_service)]
UserServiceDep = Annotated[UserService, Depends(get_user_service)]
AuthenticationManagerDep = Annotated[
    AuthenticationManager, Depends(get_authentication_manager)
]
