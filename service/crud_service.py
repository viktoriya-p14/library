from abc import ABC, abstractmethod

from app.entity import Base


class CrudService[T: Base](ABC):
    """Операции, общие для сервисов всех сущностей."""

    @abstractmethod
    def find_all(self) -> list[T]: ...

    @abstractmethod
    def find_by_id(self, entity_id: int) -> T | None: ...

    @abstractmethod
    def get_by_id(self, entity_id: int) -> T:
        """Найти запись или выбросить NotFoundError."""

    @abstractmethod
    def save(self, entity: T) -> T: ...

    @abstractmethod
    def delete_by_id(self, entity_id: int) -> None: ...
