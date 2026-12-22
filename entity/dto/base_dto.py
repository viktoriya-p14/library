from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints
from pydantic.alias_generators import to_camel

# Непустая строка (аналог @NotBlank), которая помещается в столбец таблицы
NotBlankStr = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)
]


class BaseDTO(BaseModel):
    """Общий предок DTO: в Python поля snake_case, в JSON - camelCase."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)
