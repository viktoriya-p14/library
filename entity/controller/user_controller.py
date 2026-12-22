from http import HTTPStatus

from fastapi import APIRouter

from app.config.dependencies import UserServiceDep
from app.dto import CreateUserDTO, UpdateUserDTO, UserDTO
from app.exception import NotFoundError

router = APIRouter(prefix="/api/users", tags=["Пользователи"])


@router.get("", summary="Получить всех пользователей")
def get_all_users(service: UserServiceDep) -> list[UserDTO]:
    return [UserDTO.from_entity(user) for user in service.find_all()]


@router.get("/email/{email}", summary="Получить пользователя по email")
def get_user_by_email(email: str, service: UserServiceDep) -> UserDTO:
    user = service.find_by_email(email)
    if user is None:
        raise NotFoundError("Пользователь не найден")
    return UserDTO.from_entity(user)


@router.get("/{user_id}", summary="Получить пользователя по ID")
def get_user_by_id(user_id: int, service: UserServiceDep) -> UserDTO:
    return UserDTO.from_entity(service.get_by_id(user_id))


@router.post("", status_code=HTTPStatus.CREATED, summary="Создать пользователя")
def create_user(dto: CreateUserDTO, service: UserServiceDep) -> UserDTO:
    return UserDTO.from_entity(service.create(dto))


@router.put("/{user_id}", summary="Обновить пользователя")
def update_user(user_id: int, dto: UpdateUserDTO, service: UserServiceDep) -> UserDTO:
    return UserDTO.from_entity(service.update(user_id, dto))


@router.delete(
    "/{user_id}", status_code=HTTPStatus.NO_CONTENT, summary="Удалить пользователя"
)
def delete_user(user_id: int, service: UserServiceDep) -> None:
    service.delete_by_id(user_id)
