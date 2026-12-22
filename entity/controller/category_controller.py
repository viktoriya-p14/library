from http import HTTPStatus

from fastapi import APIRouter

from app.config.dependencies import BookServiceDep, CategoryServiceDep
from app.dto import BookDTO, CategoryDTO, CreateCategoryDTO

router = APIRouter(prefix="/api/categories", tags=["Категории"])


@router.get("", summary="Получить все категории")
def get_all_categories(service: CategoryServiceDep) -> list[CategoryDTO]:
    return [CategoryDTO.from_entity(category) for category in service.find_all()]


@router.get("/search", summary="Найти категории по названию")
def search_categories(name: str, service: CategoryServiceDep) -> list[CategoryDTO]:
    return [
        CategoryDTO.from_entity(category)
        for category in service.find_by_name_containing(name)
    ]


@router.get("/{category_id}", summary="Получить категорию по ID")
def get_category_by_id(category_id: int, service: CategoryServiceDep) -> CategoryDTO:
    return CategoryDTO.from_entity(service.get_by_id(category_id))


@router.get("/{category_id}/books", summary="Получить книги категории")
def get_category_books(
    category_id: int, service: CategoryServiceDep, book_service: BookServiceDep
) -> list[BookDTO]:
    category = service.get_by_id(category_id)
    return [
        BookDTO.from_entity(book)
        for book in book_service.find_by_category_id(category.id)
    ]


@router.post("", status_code=HTTPStatus.CREATED, summary="Создать категорию")
def create_category(dto: CreateCategoryDTO, service: CategoryServiceDep) -> CategoryDTO:
    return CategoryDTO.from_entity(service.create(dto))


@router.put("/{category_id}", summary="Обновить категорию")
def update_category(
    category_id: int, dto: CreateCategoryDTO, service: CategoryServiceDep
) -> CategoryDTO:
    return CategoryDTO.from_entity(service.update(category_id, dto))


@router.delete(
    "/{category_id}",
    status_code=HTTPStatus.NO_CONTENT,
    summary="Удалить категорию и её книги",
)
def delete_category(category_id: int, service: CategoryServiceDep) -> None:
    service.delete_by_id(category_id)
