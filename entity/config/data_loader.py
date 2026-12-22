import logging
from datetime import date

from sqlalchemy.orm import Session

from app.config.security import PasswordEncoder
from app.entity import Author, Book, Category, User
from app.repository import (
    AuthorRepository,
    BookRepository,
    CategoryRepository,
    UserRepository,
)

logger = logging.getLogger(__name__)


class DataLoader:
    """Заполняет пустую базу тестовыми данными при запуске приложения."""

    TEST_PASSWORD = "password123"

    def __init__(self, session: Session, password_encoder: PasswordEncoder) -> None:
        self._authors = AuthorRepository(session)
        self._categories = CategoryRepository(session)
        self._books = BookRepository(session)
        self._users = UserRepository(session)
        self._password_encoder = password_encoder

    def run(self) -> None:
        if self._users.count() > 0:
            logger.info("В базе уже есть данные, загрузка пропущена")
            return
        self._load_books()
        self._load_users()
        logger.info("Тестовые данные загружены успешно!")

    def _load_books(self) -> None:
        fiction = self._categories.save(
            Category(
                name="Художественная литература",
                description="Романы, повести, рассказы",
            )
        )
        self._categories.save(
            Category(name="Научная литература", description="Учебники, научные труды")
        )
        self._categories.save(
            Category(name="История", description="Исторические книги")
        )

        tolstoy = self._authors.save(
            Author(
                first_name="Лев",
                last_name="Толстой",
                birth_date=date(1828, 9, 9),
                biography="Русский писатель и мыслитель",
            )
        )
        pushkin = self._authors.save(
            Author(
                first_name="Александр",
                last_name="Пушкин",
                birth_date=date(1799, 6, 6),
                biography="Русский поэт, драматург и прозаик",
            )
        )

        self._books.save(
            Book(
                title="Война и мир",
                isbn="978-5-17-123456-7",
                publication_date=date(1869, 1, 1),
                available_copies=5,
                author=tolstoy,
                category=fiction,
            )
        )
        self._books.save(
            Book(
                title="Евгений Онегин",
                isbn="978-5-17-123457-4",
                publication_date=date(1833, 1, 1),
                available_copies=3,
                author=pushkin,
                category=fiction,
            )
        )

    def _load_users(self) -> None:
        self._create_user("admin@library.com", "Администратор", "Системы")
        self._create_user("user@library.com", "Пользователь", "Иванов")

    def _create_user(self, email: str, first_name: str, last_name: str) -> None:
        self._users.save(
            User(
                email=email,
                password=self._password_encoder.encode(self.TEST_PASSWORD),
                first_name=first_name,
                last_name=last_name,
            )
        )
