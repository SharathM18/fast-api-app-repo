# tests/integration/test_users_api.py
#
# INTEGRATION TESTS — test full HTTP request/response cycle.
# Uses FastAPI TestClient which runs the real app in-process.
# Tests the router, service, models, and validation all together.
# Slightly slower than unit tests but still fast (no real network).
#
# Marker: @pytest.mark.integration

import pytest
from app.routers.users import get_service
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(autouse=True)
def reset_service() -> None:
    """
    Reset the user store before each test.
    autouse=True means this runs for every test automatically
    without needing to declare it in every test function.
    """
    get_service().clear()


@pytest.fixture
def client() -> TestClient:
    """TestClient wraps the FastAPI app for HTTP testing."""
    return TestClient(app)


# ── POST /users ───────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestCreateUser:
    def test_returns_201_with_created_user(self, client: TestClient) -> None:
        response = client.post(
            "/users/", json={"name": "Sharath", "email": "sharath@example.com"}
        )

        assert response.status_code == 201
        body = response.json()
        assert body["id"] == 1
        assert body["name"] == "Sharath"
        assert body["email"] == "sharath@example.com"

    def test_returns_422_for_missing_name(self, client: TestClient) -> None:
        response = client.post("/users/", json={"email": "sharath@example.com"})
        assert response.status_code == 422

    def test_returns_422_for_invalid_email(self, client: TestClient) -> None:
        response = client.post(
            "/users/", json={"name": "Sharath", "email": "not-an-email"}
        )
        assert response.status_code == 422

    def test_returns_422_for_empty_name(self, client: TestClient) -> None:
        response = client.post(
            "/users/", json={"name": "   ", "email": "sharath@example.com"}
        )
        assert response.status_code == 422


# ── GET /users ────────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestGetUsers:
    def test_returns_empty_list_initially(self, client: TestClient) -> None:
        response = client.get("/users/")

        assert response.status_code == 200
        assert response.json() == []

    def test_returns_all_users(self, client: TestClient) -> None:
        client.post("/users/", json={"name": "A", "email": "a@x.com"})
        client.post("/users/", json={"name": "B", "email": "b@x.com"})

        response = client.get("/users/")

        assert response.status_code == 200
        assert len(response.json()) == 2


# ── GET /users/{id} ───────────────────────────────────────────────────────────


@pytest.mark.integration
class TestGetUser:
    def test_returns_user_by_id(self, client: TestClient) -> None:
        client.post("/users/", json={"name": "Sharath", "email": "a@c.com"})

        response = client.get("/users/1")

        assert response.status_code == 200
        assert response.json()["name"] == "Sharath"

    def test_returns_404_for_missing_user(self, client: TestClient) -> None:
        response = client.get("/users/999")
        assert response.status_code == 404

    def test_returns_422_for_non_integer_id(self, client: TestClient) -> None:
        response = client.get("/users/abc")
        assert response.status_code == 422


# ── DELETE /users/{id} ────────────────────────────────────────────────────────


@pytest.mark.integration
class TestDeleteUser:
    def test_returns_204_on_success(self, client: TestClient) -> None:
        client.post("/users/", json={"name": "Sharath", "email": "a@c.com"})

        response = client.delete("/users/1")
        assert response.status_code == 204

    def test_user_no_longer_exists_after_delete(self, client: TestClient) -> None:
        client.post("/users/", json={"name": "Sharath", "email": "a@c.com"})
        client.delete("/users/1")

        response = client.get("/users/1")
        assert response.status_code == 404

    def test_returns_404_for_missing_user(self, client: TestClient) -> None:
        response = client.delete("/users/999")
        assert response.status_code == 404


# ── GET /health ───────────────────────────────────────────────────────────────


@pytest.mark.integration
class TestHealthCheck:
    def test_returns_200(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.status_code == 200

    def test_returns_ok_status(self, client: TestClient) -> None:
        response = client.get("/health")
        assert response.json()["status"] == "ok"
