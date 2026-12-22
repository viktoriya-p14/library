from http import HTTPStatus

from fastapi import APIRouter

from app.config.dependencies import AuthorServiceDep, BookServiceDep
from app.dto import AuthorDTO, BookDTO, CreateAuthorDTO

router = APIRouter(prefix="/api/authors", tags=["Авторы"])


@router.get("", summary="Получить всех авторов")
def get_all_authors(service: AuthorServiceDep) -> list[AuthorDTO]:
    return [AuthorDTO.from_entity(author) for author in service.find_all()]


@router.get("/search", summary="Найти авторов по имени или фамилии")
def search_authors(name: str, service: AuthorServiceDep) -> list[AuthorDTO]:
    return [AuthorDTO.from_entity(author) for author in service.find_by_name(name)]


@router.get("/{author_id}", summary="Получить автора по ID")
def get_author_by_id(author_id: int, service: AuthorServiceDep) -> AuthorDTO:
    return AuthorDTO.from_entity(service.get_by_id(author_id))


@router.get("/{author_id}/books", summary="Получить книги автора")
def get_author_books(
    author_id: int, service: AuthorServiceDep, book_service: BookServiceDep
) -> list[BookDTO]:
    author = service.get_by_id(author_id)
    return [
        BookDTO.from_entity(book) for book in book_service.find_by_author_id(author.id)
    ]


@router.post("", status_code=HTTPStatus.CREATED, summary="Создать автора")
def create_author(dto: CreateAuthorDTO, service: AuthorServiceDep) -> AuthorDTO:
    return AuthorDTO.from_entity(service.create(dto))


@router.put("/{author_id}", summary="Обновить автора")
def update_author(
    author_id: int, dto: CreateAuthorDTO, service: AuthorServiceDep
) -> AuthorDTO:
    return AuthorDTO.from_entity(service.update(author_id, dto))


@router.delete(
    "/{author_id}",
    status_code=HTTPStatus.NO_CONTENT,
    summary="Удалить автора и его книги",
)
def delete_author(author_id: int, service: AuthorServiceDep) -> None:
    service.delete_by_id(author_id)
