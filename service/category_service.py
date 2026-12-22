from abc import abstractmethod

from app.dto import CreateCategoryDTO
from app.entity import Category
from app.service.crud_service import CrudService


class CategoryService(CrudService[Category]):
    @abstractmethod
    def create(self, dto: CreateCategoryDTO) -> Category: ...

    @abstractmethod
    def update(self, category_id: int, dto: CreateCategoryDTO) -> Category: ...

    @abstractmethod
    def find_by_name_containing(self, name: str) -> list[Category]: ...
