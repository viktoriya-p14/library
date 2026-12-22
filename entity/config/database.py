from collections.abc import Iterator

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.config.settings import get_settings
from app.entity import Base


class Database:
    """Подключение к базе данных: движок SQLAlchemy и фабрика сессий."""

    def __init__(self, url: str, echo: bool = False, **engine_options) -> None:
        self.engine: Engine = create_engine(url, echo=echo, **engine_options)
        if self.engine.dialect.name == "sqlite":
            event.listen(self.engine, "connect", self._configure_sqlite)
        self._session_factory = sessionmaker(self.engine)

    def create_tables(self) -> None:
        """Создать недостающие таблицы."""
        Base.metadata.create_all(self.engine)

    def create_session(self) -> Session:
        return self._session_factory()

    @staticmethod
    def _configure_sqlite(connection, _record) -> None:
        # SQLite по умолчанию не проверяет внешние ключи,
        # а его lower() не понимает кириллицу ("Война" != "война")
        connection.execute("PRAGMA foreign_keys = ON")
        connection.create_function(
            "lower", 1, lambda value: value.lower() if isinstance(value, str) else value
        )


_settings = get_settings()
database = Database(_settings.database_url, echo=_settings.show_sql)


def get_session() -> Iterator[Session]:
    """Отдельная сессия базы данных на каждый HTTP-запрос."""
    with database.create_session() as session:
        yield session
