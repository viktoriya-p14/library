"""Integration-тесты авторов, категорий, пользователей и выдач."""

from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.entity import Book, Loan, User
from app.repository import BookRepository, LoanRepository


def test_author_crud(client: TestClient) -> None:
    author = {"firstName": "Антон", "lastName": "Чехов", "birthDate": "1860-01-29"}

    created = client.post("/api/authors", json=author)
    assert created.status_code == 201
    url = f"/api/authors/{created.json()['id']}"

    assert client.get(url).json()["lastName"] == "Чехов"
    assert len(client.get("/api/authors/search", params={"name": "чех"}).json()) == 1
    updated = client.put(url, json=author | {"biography": "Русский писатель"})
    assert updated.json()["biography"] == "Русский писатель"
    assert client.get(f"{url}/books").json() == []
    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_category_crud(client: TestClient) -> None:
    created = client.post("/api/categories", json={"name": "Поэзия"})
    assert created.status_code == 201
    url = f"/api/categories/{created.json()['id']}"

    assert client.post("/api/categories", json={"name": "Поэзия"}).status_code == 409
    assert client.get(url).json()["name"] == "Поэзия"
    assert client.put(url, json={"name": "Лирика"}).json()["name"] == "Лирика"
    assert len(client.get("/api/categories/search", params={"name": "лир"}).json()) == 1
    assert client.get(f"{url}/books").json() == []
    assert client.delete(url).status_code == 204


def test_user_crud(client: TestClient) -> None:
    user = {
        "email": "Reader@library.com",
        "password": "secret123",
        "firstName": "Анна",
        "lastName": "Петрова",
    }

    created = client.post("/api/users", json=user)
    assert created.status_code == 201
    assert "password" not in created.json()
    url = f"/api/users/{created.json()['id']}"

    assert client.post("/api/users", json=user).status_code == 409
    assert (
        client.get("/api/users/email/reader@library.com").json()["firstName"] == "Анна"
    )
    assert client.get("/api/users/email/nobody@library.com").status_code == 404
    del user["password"]
    assert client.put(url, json=user | {"lastName": "Смирнова"}).status_code == 200
    assert client.get(url).json()["lastName"] == "Смирнова"
    # Пароль при обновлении не передавали, старый продолжает действовать
    credentials = {"email": "reader@library.com", "password": "secret123"}
    assert client.post("/api/auth/login", json=credentials).status_code == 200


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("email", "not-an-email", "Некорректный email"),
        ("password", "123", "Пароль должен быть не короче 6 символов"),
        ("firstName", " ", "Поле не может быть пустым"),
    ],
)
def test_create_user_with_wrong_field_should_return_bad_request(
    client: TestClient, field: str, value: str, message: str
) -> None:
    user = {
        "email": "reader@library.com",
        "password": "secret123",
        "firstName": "Анна",
        "lastName": "Петрова",
    }

    response = client.post("/api/users", json=user | {field: value})

    assert response.status_code == 400
    assert response.json()["errors"] == {field: message}


class TestLoanController:
    @pytest.fixture(autouse=True)
    def set_up(
        self, client: TestClient, session: Session, book: Book, user: User
    ) -> None:
        self.client = client
        self.session = session
        self.book = BookRepository(session).save(book)
        self.user = user
        self.payload = {"bookId": book.id, "userId": user.id}

    def _copies(self) -> int:
        return self.client.get(f"/api/books/{self.book.id}").json()["availableCopies"]

    def test_issue_extend_and_return(self) -> None:
        created = self.client.post("/api/loans", json=self.payload)
        assert created.status_code == 201
        assert created.json()["status"] == "ACTIVE"
        assert created.json()["bookTitle"] == "Война и мир"
        assert self._copies() == 4
        url = f"/api/loans/{created.json()['id']}"

        # Пока книга на руках, её нельзя выдать повторно и удалить связанные записи
        assert self.client.post("/api/loans", json=self.payload).status_code == 409
        for protected_url in (
            url,
            f"/api/books/{self.book.id}",
            f"/api/users/{self.user.id}",
            f"/api/authors/{self.book.author.id}",
            f"/api/categories/{self.book.category.id}",
        ):
            assert self.client.delete(protected_url).status_code == 409

        due_date = (datetime.now() + timedelta(days=30)).isoformat()
        assert (
            self.client.put(url, json={"dueDate": due_date}).json()["dueDate"]
            == due_date
        )
        assert len(self.client.get("/api/loans/active").json()) == 1

        returned = self.client.post(f"{url}/return")
        assert returned.json()["status"] == "RETURNED"
        assert self._copies() == 5
        assert self.client.post(f"{url}/return").status_code == 409
        assert self.client.get("/api/loans/active").json() == []
        assert len(self.client.get(f"/api/loans/user/{self.user.id}").json()) == 1
        assert self.client.delete(url).status_code == 204

    def test_overdue_loan(self) -> None:
        loan = Loan(
            book=self.book, user=self.user, due_date=datetime.now() - timedelta(days=1)
        )
        LoanRepository(self.session).save(loan)

        overdue = self.client.get("/api/loans/overdue").json()

        assert [item["status"] for item in overdue] == ["OVERDUE"]
        assert len(self.client.get("/api/books/overdue").json()) == 1

    def test_due_date_in_past_should_return_bad_request(self) -> None:
        response = self.client.post(
            "/api/loans", json=self.payload | {"dueDate": "2020-01-01T00:00:00Z"}
        )

        assert response.status_code == 400
        assert response.json()["errors"] == {
            "dueDate": "Срок возврата должен быть в будущем"
        }

    def test_unknown_book_should_return_bad_request(self) -> None:
        response = self.client.post("/api/loans", json=self.payload | {"bookId": 999})

        assert response.status_code == 400
