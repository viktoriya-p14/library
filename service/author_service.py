from abc import abstractmethod

from app.dto import CreateAuthorDTO
from app.entity import Author
from app.service.crud_service import CrudService


class AuthorService(CrudService[Author]):
    @abstractmethod
    def create(self, dto: CreateAuthorDTO) -> Author: ...

    @abstractmethod
    def update(self, author_id: int, dto: CreateAuthorDTO) -> Author: ...

    @abstractmethod
    def find_by_name(self, name: str) -> list[Author]: ...
