from abc import abstractmethod

from app.dto import CreateUserDTO, UpdateUserDTO
from app.entity import User
from app.service.crud_service import CrudService


class UserService(CrudService[User]):
    @abstractmethod
    def create(self, dto: CreateUserDTO) -> User: ...

    @abstractmethod
    def update(self, user_id: int, dto: UpdateUserDTO) -> User: ...

    @abstractmethod
    def find_by_email(self, email: str) -> User | None: ...
