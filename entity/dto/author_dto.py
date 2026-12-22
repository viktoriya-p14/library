from datetime import date
from typing import Self

from app.dto.base_dto import BaseDTO, NotBlankStr
from app.entity import Author


class AuthorDTO(BaseDTO):
    """Автор в ответах API."""

    id: int
    first_name: str
    last_name: str
    birth_date: date | None
    biography: str | None

    @classmethod
    def from_entity(cls, author: Author) -> Self:
        return cls(
            id=author.id,
            first_name=author.first_name,
            last_name=author.last_name,
            birth_date=author.birth_date,
            biography=author.biography,
        )


class CreateAuthorDTO(BaseDTO):
    """Данные для создания и обновления автора."""

    first_name: NotBlankStr
    last_name: NotBlankStr
    birth_date: date | None = None
    biography: str | None = None
