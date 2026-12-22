# Система управления библиотекой

Учебный проект по дисциплине «Программирование на Kotlin» (СПбГЭТУ «ЛЭТИ»).
Проект объединяет пять практических работ и написан на Python: общие требования
курса разрешают любой объектно-ориентированный язык.

## Что умеет

- хранит книги, авторов, категории, пользователей и выдачи в PostgreSQL;
- предоставляет REST API с CRUD-операциями для всех сущностей и поиском;
- выдаёт книги, продлевает срок, принимает возврат, показывает просроченные выдачи;
- пускает к данным только пользователей, которые вошли в систему;
- покрыт unit- и integration-тестами.

## Запуск

Нужен Python 3.12 или новее.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux и macOS
pip install -r requirements.txt
```

Скопируйте `.env.example` в `.env` и выберите базу данных.

**PostgreSQL.** Создайте базу `library_db` командой `CREATE DATABASE library_db;`
или запустите готовый контейнер: `docker compose up -d`. Логин и пароль укажите
в `DATABASE_URL`.

**SQLite.** Ничего устанавливать не нужно: в `.env` закомментируйте строку
с PostgreSQL и раскомментируйте строку с SQLite.

```bash
python -m app.main
```

Таблицы и тестовые данные создаются при первом запуске.

- Swagger UI, где можно выполнить любой запрос: http://localhost:8080/docs
- Вход: `admin@library.com` или `user@library.com`, пароль `password123`

## Структура

```
app/
├── main.py         главный класс приложения
├── controller/     REST-контроллеры (обработка HTTP-запросов)
├── service/        интерфейсы сервисов, в impl/ - бизнес-логика
├── repository/     доступ к базе данных
├── entity/         сущности (таблицы БД)
├── dto/            объекты для передачи данных и валидация
├── config/         настройки, база данных, безопасность, тестовые данные
└── exception/      исключения и их преобразование в HTTP-ответы
tests/
├── unit/           сервисы с моками вместо репозиториев
├── repository/     репозитории на базе SQLite в памяти
└── integration/    запросы к API через все слои
postman/            коллекция запросов для Postman
```

## Соответствие практикам

| Практика | В методичке (Java) | В проекте (Python) |
| --- | --- | --- |
| 1. Проект и базовые классы | Spring Boot, пакеты, `@Entity` | FastAPI, те же пакеты, `app/entity` |
| 2. База данных | Spring Data JPA, `JpaRepository`, `DataLoader` | SQLAlchemy, `BaseRepository`, `DataLoader` |
| 3. REST API | `@RestController`, DTO, `@Valid`, Postman | `APIRouter`, DTO на Pydantic, Postman |
| 4. Безопасность | Spring Security, BCrypt, сессии | `AuthenticationManager`, `SessionManager`, `RoleRequired`, BCrypt |
| 5. Тестирование | JUnit 5, Mockito, MockMvc | pytest, `unittest.mock`, `TestClient` |

## Эндпоинты

| Метод | Адрес | Действие |
| --- | --- | --- |
| POST | `/api/auth/login`, `/api/auth/logout` | вход и выход |
| GET, POST | `/api/books`, `/api/authors`, `/api/categories`, `/api/users`, `/api/loans` | список и создание |
| GET, PUT, DELETE | те же адреса с `/{id}` | чтение, обновление, удаление |
| GET | `/api/books/search?title=`, `/available`, `/overdue` | поиск, доступные и просроченные книги |
| GET | `/api/authors/search?name=`, `/api/categories/search?name=` | поиск |
| GET | `/api/authors/{id}/books`, `/api/categories/{id}/books` | книги автора и категории |
| GET | `/api/users/email/{email}` | пользователь по email |
| GET | `/api/loans/active`, `/overdue`, `/user/{id}` | выборки выдач |
| POST | `/api/loans/{id}/return` | возврат книги |

Коды ответов: 400 - ошибка в данных, 401 - нужен вход, 404 - запись не найдена,
409 - операция противоречит данным (например, нет свободных экземпляров).

## Тесты

```bash
pytest                  # все тесты
pytest --cov=app        # с отчётом о покрытии
ruff check .            # проверка стиля кода
```

База данных для тестов не нужна. Для Postman импортируйте файл из папки `postman`,
запустите приложение и нажмите «Run collection».

## Отличия от примеров методички

- Неверный пароль возвращает 401, а не 400: этот код означает ошибку аутентификации.
- Тестовых пользователей создаёт `DataLoader`. Готовый BCrypt-хеш из SQL-скрипта
  практики 4 не соответствует паролю `password123`, войти с ним нельзя.
- Просрочка (`OVERDUE`) вычисляется при чтении, потому что зависит от текущего времени.
- Книгу, автора, категорию и пользователя нельзя удалить, пока есть невозвращённые книги.
