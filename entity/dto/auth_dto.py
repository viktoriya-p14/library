from typing import Annotated

from pydantic import ConfigDict, StringConstraints

from app.dto.base_dto import BaseDTO


class LoginRequest(BaseDTO):
    """Данные для входа в систему."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {"email": "admin@library.com", "password": "password123"}
        }
    )

    email: Annotated[
        str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=1)
    ]
    password: Annotated[str, StringConstraints(min_length=1)]


class LoginResponse(BaseDTO):
    message: str
    user_id: int
    email: str
    role: str


class MessageResponse(BaseDTO):
    message: str
