"""Integration-тесты книг: HTTP-запрос проходит через все слои до базы данных."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.entity import Author, Book, Category
from app.repository import AuthorRepository, BookRepository, CategoryRepository


class TestBookController:
    @pytest.fixture(autouse=True)
    def set_up(
        self, client: TestClient, session: Session, author: Author, category: Category
    ) -> None:
        self.client = client
        self.book_repository = BookRepository(session)
        self.author = AuthorRepository(session).save(author)
        self.category = CategoryRepository(session).save(category)
        self.payload = {
            "title": "Война и мир",
            "isbn": "978-5-17-123456-7",
            "publicationDate": "1869-01-01",
            "availableCopies": 5,
            "authorId": author.id,
            "categoryId": category.id,
        }

    def test_get_all_books_should_return_empty_list(self) -> None:
        response = self.client.get("/api/books")

        assert response.status_code == 200
        assert response.headers["content-type"] == "application/json"
        assert response.json() == []

    def test_create_book_should_return_created_book(self) -> None:
        response = self.client.post("/api/books", json=self.payload)

        assert response.status_code == 201
        created = response.json()
        assert created == self.payload | {
            "id": created["id"],
            "authorName": "Лев Толстой",
            "categoryName": "Художественная литература",
        }

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("title", "   "),
            ("isbn", ""),
            ("publicationDate", None),
            ("availableCopies", 0),
            ("authorId", 999),
            ("categoryId", 999),
        ],
    )
    def test_create_book_with_wrong_field_should_return_bad_request(
        self, field, value
    ) -> None:
        response = self.client.post("/api/books", json=self.payload | {field: value})

        assert response.status_code == 400
        assert self.book_repository.count() == 0

    def test_create_book_without_title_should_name_the_field(self) -> None:
        del self.payload["title"]

        response = self.client.post("/api/books", json=self.payload)

        assert response.status_code == 400
        assert response.json()["errors"] == {"title": "Обязательное поле"}

    def test_create_book_with_same_isbn_should_return_conflict(self) -> None:
        self.client.post("/api/books", json=self.payload)

        assert self.client.post("/api/books", json=self.payload).status_code == 409

    def test_get_book_by_id_when_book_exists_should_return_book(
        self, book: Book
    ) -> None:
        self.book_repository.save(book)

        response = self.client.get(f"/api/books/{book.id}")

        assert response.status_code == 200
        assert response.json()["id"] == book.id
        assert response.json()["title"] == "Война и мир"

    def test_book_not_exists_should_return_not_found(self) -> None:
        assert self.client.get("/api/books/999").status_code == 404
        assert self.client.put("/api/books/999", json=self.payload).status_code == 404
        assert self.client.delete("/api/books/999").status_code == 404

    def test_update_book_should_return_updated_book(self, book: Book) -> None:
        self.book_repository.save(book)
        changes = {"title": "Война и мир (обновлено)", "availableCopies": 0}

        response = self.client.put(f"/api/books/{book.id}", json=self.payload | changes)

        assert response.status_code == 200
        assert response.json()["title"] == "Война и мир (обновлено)"
        assert response.json()["availableCopies"] == 0

    def test_delete_book_should_return_no_content(self, book: Book) -> None:
        self.book_repository.save(book)

        assert self.client.delete(f"/api/books/{book.id}").status_code == 204
        assert self.client.get(f"/api/books/{book.id}").status_code == 404

    def test_search_books_should_return_matching_books(self, book: Book) -> None:
        self.book_repository.save(book)

        response = self.client.get("/api/books/search", params={"title": "война"})

        assert response.status_code == 200
        assert [item["title"] for item in response.json()] == ["Война и мир"]

    def test_available_books_should_skip_books_without_copies(self, book: Book) -> None:
        book.available_copies = 0
        self.book_repository.save(book)

        assert self.client.get("/api/books/available").json() == []
