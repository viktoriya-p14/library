from sqlalchemy import select

from app.entity import Category
from app.repository.base_repository import BaseRepository


class CategoryRepository(BaseRepository[Category]):
    entity_class = Category

    def find_by_name(self, name: str) -> Category | None:
        return self._fetch_one(select(Category).where(Category.name == name))

    def find_by_name_containing_ignore_case(self, name: str) -> list[Category]:
        return self._fetch_all(
            select(Category).where(Category.name.icontains(name, autoescape=True))
        )

    def exists_by_name(self, name: str) -> bool:
        return self.find_by_name(name) is not None
