from http import HTTPStatus

from fastapi import APIRouter

from app.config.dependencies import BookServiceDep
from app.dto import BookDTO, CreateBookDTO, UpdateBookDTO

router = APIRouter(prefix="/api/books", tags=["Книги"])


@router.get("", summary="Получить все книги")
def get_all_books(service: BookServiceDep) -> list[BookDTO]:
    return [BookDTO.from_entity(book) for book in service.find_all()]


@router.get("/search", summary="Найти книги по названию")
def search_books(title: str, service: BookServiceDep) -> list[BookDTO]:
    return [
        BookDTO.from_entity(book) for book in service.find_by_title_containing(title)
    ]


@router.get("/available", summary="Получить доступные книги")
def get_available_books(service: BookServiceDep) -> list[BookDTO]:
    return [BookDTO.from_entity(book) for book in service.find_available_books()]


@router.get("/overdue", summary="Получить книги с истёкшим сроком возврата")
def get_overdue_books(service: BookServiceDep) -> list[BookDTO]:
    return [BookDTO.from_entity(book) for book in service.find_overdue_books()]


@router.get("/{book_id}", summary="Получить книгу по ID")
def get_book_by_id(book_id: int, service: BookServiceDep) -> BookDTO:
    return BookDTO.from_entity(service.get_by_id(book_id))


@router.post("", status_code=HTTPStatus.CREATED, summary="Создать книгу")
def create_book(dto: CreateBookDTO, service: BookServiceDep) -> BookDTO:
    return BookDTO.from_entity(service.create(dto))


@router.put("/{book_id}", summary="Обновить книгу")
def update_book(book_id: int, dto: UpdateBookDTO, service: BookServiceDep) -> BookDTO:
    return BookDTO.from_entity(service.update(book_id, dto))


@router.delete("/{book_id}", status_code=HTTPStatus.NO_CONTENT, summary="Удалить книгу")
def delete_book(book_id: int, service: BookServiceDep) -> None:
    service.delete_by_id(book_id)
