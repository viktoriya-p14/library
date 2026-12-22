from app.dto import CreateAuthorDTO
from app.entity import Author
from app.exception import ConflictError
from app.repository import AuthorRepository
from app.service.author_service import AuthorService
from app.service.impl.crud_service_impl import CrudServiceImpl


class AuthorServiceImpl(CrudServiceImpl[Author, AuthorRepository], AuthorService):
    not_found_message = "Автор не найден"

    def create(self, dto: CreateAuthorDTO) -> Author:
        return self.save(Author(**dto.model_dump()))

    def update(self, author_id: int, dto: CreateAuthorDTO) -> Author:
        author = self.get_by_id(author_id)
        author.first_name = dto.first_name
        author.last_name = dto.last_name
        author.birth_date = dto.birth_date
        author.biography = dto.biography
        return self.save(author)

    def find_by_name(self, name: str) -> list[Author]:
        return self._repository.find_by_first_name_or_last_name(name)

    def _check_can_delete(self, author: Author) -> None:
        if author.has_active_loans():
            raise ConflictError("Нельзя удалить автора: его книги выданы читателям")
