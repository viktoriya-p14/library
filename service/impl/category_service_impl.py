from app.dto import CreateCategoryDTO
from app.entity import Category
from app.exception import ConflictError
from app.repository import CategoryRepository
from app.service.category_service import CategoryService
from app.service.impl.crud_service_impl import CrudServiceImpl


class CategoryServiceImpl(
    CrudServiceImpl[Category, CategoryRepository], CategoryService
):
    not_found_message = "Категория не найдена"

    def create(self, dto: CreateCategoryDTO) -> Category:
        self._check_name_is_free(dto.name)
        return self.save(Category(**dto.model_dump()))

    def update(self, category_id: int, dto: CreateCategoryDTO) -> Category:
        category = self.get_by_id(category_id)
        if dto.name != category.name:
            self._check_name_is_free(dto.name)
        category.name = dto.name
        category.description = dto.description
        return self.save(category)

    def find_by_name_containing(self, name: str) -> list[Category]:
        return self._repository.find_by_name_containing_ignore_case(name)

    def _check_name_is_free(self, name: str) -> None:
        if self._repository.exists_by_name(name):
            raise ConflictError("Категория с таким названием уже существует")

    def _check_can_delete(self, category: Category) -> None:
        if category.has_active_loans():
            raise ConflictError("Нельзя удалить категорию: её книги выданы читателям")
