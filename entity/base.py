from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Общий предок всех сущностей: добавляет автоинкрементный первичный ключ."""

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, sort_order=-1)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(id={self.id})"
