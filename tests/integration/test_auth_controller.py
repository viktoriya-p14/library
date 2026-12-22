"""Integration-тесты входа, выхода и защиты эндпоинтов."""

import pytest
from fastapi.testclient import TestClient

PROTECTED_URLS = [
    "/api/books",
    "/api/authors",
    "/api/categories",
    "/api/users",
    "/api/loans",
]


@pytest.mark.parametrize("url", PROTECTED_URLS)
def test_request_without_login_should_return_unauthorized(
    anonymous_client: TestClient, url: str
) -> None:
    assert anonymous_client.get(url).status_code == 401
    assert anonymous_client.post(url, json={}).status_code == 401
    assert anonymous_client.put(f"{url}/1", json={}).status_code == 401
    assert anonymous_client.delete(f"{url}/1").status_code == 401


@pytest.mark.parametrize("url", PROTECTED_URLS)
def test_request_after_login_should_work(client: TestClient, url: str) -> None:
    assert client.get(url).status_code == 200


def test_login_should_return_user_and_session_cookie(
    anonymous_client: TestClient,
) -> None:
    response = anonymous_client.post(
        "/api/auth/login", json={"email": "Test@library.com", "password": "password123"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "test@library.com"
    assert response.json()["role"] == "USER"
    assert "SESSIONID" in response.cookies
    assert "HttpOnly" in response.headers["set-cookie"]


@pytest.mark.parametrize(
    ("email", "password"),
    [("test@library.com", "wrong"), ("nobody@library.com", "password123")],
)
def test_login_with_wrong_credentials_should_fail(
    anonymous_client: TestClient, email: str, password: str
) -> None:
    response = anonymous_client.post(
        "/api/auth/login", json={"email": email, "password": password}
    )

    assert response.status_code == 401
    assert response.json() == {"message": "Неверный email или пароль"}
    assert "SESSIONID" not in response.cookies


def test_login_without_password_should_return_bad_request(
    anonymous_client: TestClient,
) -> None:
    response = anonymous_client.post(
        "/api/auth/login", json={"email": "test@library.com"}
    )

    assert response.status_code == 400


def test_logout_should_close_session(client: TestClient) -> None:
    session_id = client.cookies["SESSIONID"]

    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/books").status_code == 401

    # Старый идентификатор сессии тоже больше не действует
    client.cookies.set("SESSIONID", session_id)
    assert client.get("/api/books").status_code == 401
