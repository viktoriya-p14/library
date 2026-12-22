from app.entity import Base
from app.exception import NotFoundError
from app.repository import BaseRepository
from app.service.crud_service import CrudService


class CrudServiceImpl[T: Base, R: BaseRepository](CrudService[T]):
    """Общая реализация CRUD поверх репозитория."""

    not_found_message = "Запись не найдена"

    def __init__(self, repository: R) -> None:
        self._repository = repository

    def find_all(self) -> list[T]:
        return self._repository.find_all()

    def find_by_id(self, entity_id: int) -> T | None:
        return self._repository.find_by_id(entity_id)

    def get_by_id(self, entity_id: int) -> T:
        entity = self.find_by_id(entity_id)
        if entity is None:
            raise NotFoundError(self.not_found_message)
        return entity

    def save(self, entity: T) -> T:
        return self._repository.save(entity)

    def delete_by_id(self, entity_id: int) -> None:
        self._check_can_delete(self.get_by_id(entity_id))
        self._repository.delete_by_id(entity_id)

    def _check_can_delete(self, entity: T) -> None:
        """Наследник может запретить удаление, выбросив ConflictError."""
