import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import uvicorn
from fastapi import Depends, FastAPI

from app.config.data_loader import DataLoader
from app.config.database import database
from app.config.dependencies import RoleRequired, password_encoder
from app.config.settings import get_settings
from app.controller import (
    auth_controller,
    author_controller,
    book_controller,
    category_controller,
    loan_controller,
    user_controller,
)
from app.exception.handlers import register_exception_handlers


class LibraryManagementApplication:
    """Главный класс: собирает приложение из контроллеров и настроек."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self.app = self._create()

    def _create(self) -> FastAPI:
        app = FastAPI(
            title="Library Management API",
            description="API для системы управления библиотекой",
            lifespan=self._lifespan,
        )
        self._register_controllers(app)
        register_exception_handlers(app)
        return app

    def run(self) -> None:
        logging.basicConfig(level=logging.INFO)
        uvicorn.run(
            self.app, host=self._settings.server_host, port=self._settings.server_port
        )

    @asynccontextmanager
    async def _lifespan(self, _: FastAPI) -> AsyncIterator[None]:
        """Подготовка базы данных перед приёмом запросов."""
        database.create_tables()
        if self._settings.load_test_data:
            with database.create_session() as session:
                DataLoader(session, password_encoder).run()
        yield

    @staticmethod
    def _register_controllers(app: FastAPI) -> None:
        # Вход и выход доступны всем, остальные адреса - только роли USER
        app.include_router(auth_controller.router)
        for controller in (
            book_controller,
            author_controller,
            category_controller,
            user_controller,
            loan_controller,
        ):
            app.include_router(
                controller.router, dependencies=[Depends(RoleRequired("USER"))]
            )


application = LibraryManagementApplication()
app = application.app

if __name__ == "__main__":
    application.run()
