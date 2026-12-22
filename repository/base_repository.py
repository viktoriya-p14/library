from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.entity import Base


class BaseRepository[T: Base]:
    """Готовые CRUD-методы для любой сущности (аналог JpaRepository).

    Наследник указывает только класс сущности в поле entity_class.
    """

    entity_class: type[T]

    def __init__(self, session: Session) -> None:
        self._session = session

    def find_all(self) -> list[T]:
        return self._fetch_all(select(self.entity_class))

    def find_by_id(self, entity_id: int) -> T | None:
        return self._session.get(self.entity_class, entity_id)

    def find_by_id_for_update(self, entity_id: int) -> T | None:
        """Найти запись и заблокировать её строку до конца транзакции.

        Нужно там, где параллельные запросы меняют одно и то же значение:
        например, чтобы последний экземпляр книги не выдали дважды.
        """
        return self._fetch_one(
            select(self.entity_class)
            .where(self.entity_class.id == entity_id)
            .with_for_update(of=self.entity_class)
            .execution_options(populate_existing=True)
        )

    def save(self, entity: T) -> T:
        """Добавить или обновить запись. Все изменения сессии фиксируются вместе."""
        self._session.add(entity)
        self._commit()
        self._session.refresh(entity)
        return entity

    def delete_by_id(self, entity_id: int) -> None:
        entity = self.find_by_id(entity_id)
        if entity is not None:
            self._session.delete(entity)
            self._commit()

    def count(self) -> int:
        return (
            self._session.scalar(select(func.count()).select_from(self.entity_class))
            or 0
        )

    def _fetch_all(self, query: Select[Any]) -> list[T]:
        ordered = query.order_by(self.entity_class.id)
        return list(self._session.scalars(ordered).unique())

    def _fetch_one(self, query: Select[Any]) -> T | None:
        return self._session.scalars(query).unique().one_or_none()

    def _commit(self) -> None:
        try:
            self._session.commit()
        except Exception:
            self._session.rollback()
            raise
