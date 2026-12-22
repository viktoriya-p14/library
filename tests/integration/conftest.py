from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config.database import get_session
from app.config.dependencies import password_encoder
from app.entity import User
from app.main import app
from app.repository import UserRepository


@pytest.fixture
def anonymous_client(session: Session, user: User) -> Iterator[TestClient]:
    """Клиент без входа в систему. В базе есть один пользователь."""
    user.password = password_encoder.encode(user.password)
    UserRepository(session).save(user)
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def client(anonymous_client: TestClient) -> TestClient:
    """Клиент, который уже вошёл в систему."""
    response = anonymous_client.post(
        "/api/auth/login", json={"email": "test@library.com", "password": "password123"}
    )
    assert response.status_code == 200
    return anonymous_client
