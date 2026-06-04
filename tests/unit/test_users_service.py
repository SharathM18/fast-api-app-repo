# tests/unit/test_users_service.py
#
# UNIT TESTS — test business logic in isolation.
# No HTTP, no FastAPI, no test client.
# Just the service class directly.
# Fast — runs in milliseconds.
#
# Marker: @pytest.mark.unit

import pytest

from app.models import UserCreate
from app.service import UserNotFoundError, UsersService


@pytest.fixture
def service() -> UsersService:
    """Fresh service instance for every test — no shared state."""
    svc = UsersService()
    yield svc
    svc.clear()


# ── create() ──────────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestCreate:
    def test_creates_user_with_correct_data(self, service: UsersService) -> None:
        data = UserCreate(name="Sharath", email="sharath@example.com")
        user = service.create(data)

        assert user.id == 1
        assert user.name == "Sharath"
        assert user.email == "sharath@example.com"

    def test_auto_increments_id(self, service: UsersService) -> None:
        first = service.create(UserCreate(name="A", email="a@x.com"))
        second = service.create(UserCreate(name="B", email="b@x.com"))

        assert first.id == 1
        assert second.id == 2

    def test_stores_user_for_retrieval(self, service: UsersService) -> None:
        service.create(UserCreate(name="Sharath", email="sharath@example.com"))

        all_users = service.get_all()
        assert len(all_users) == 1
        assert all_users[0].name == "Sharath"


# ── get_all() ─────────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestGetAll:
    def test_returns_empty_list_when_no_users(self, service: UsersService) -> None:
        assert service.get_all() == []

    def test_returns_all_created_users(self, service: UsersService) -> None:
        service.create(UserCreate(name="A", email="a@x.com"))
        service.create(UserCreate(name="B", email="b@x.com"))

        result = service.get_all()
        assert len(result) == 2


# ── get_by_id() ───────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestGetById:
    def test_returns_correct_user(self, service: UsersService) -> None:
        service.create(UserCreate(name="Sharath", email="sharath@example.com"))
        user = service.get_by_id(1)

        assert user.name == "Sharath"

    def test_raises_when_user_not_found(self, service: UsersService) -> None:
        with pytest.raises(UserNotFoundError, match="User 999 not found"):
            service.get_by_id(999)


# ── delete() ──────────────────────────────────────────────────────────────────


@pytest.mark.unit
class TestDelete:
    def test_removes_user_from_store(self, service: UsersService) -> None:
        service.create(UserCreate(name="Sharath", email="sharath@example.com"))
        service.delete(1)

        assert service.get_all() == []

    def test_raises_when_deleting_nonexistent_user(self, service: UsersService) -> None:
        with pytest.raises(UserNotFoundError):
            service.delete(999)

    def test_deletes_only_specified_user(self, service: UsersService) -> None:
        service.create(UserCreate(name="A", email="a@x.com"))
        service.create(UserCreate(name="B", email="b@x.com"))

        service.delete(1)

        remaining = service.get_all()
        assert len(remaining) == 1
        assert remaining[0].name == "B"


# ── Pydantic model validation ──────────────────────────────────────────────────


@pytest.mark.unit
class TestUserCreateValidation:
    def test_rejects_empty_name(self) -> None:
        with pytest.raises(ValueError):
            UserCreate(name="   ", email="a@x.com")

    def test_rejects_invalid_email(self) -> None:
        with pytest.raises(ValueError):
            UserCreate(name="Sharath", email="not-an-email")

    def test_lowercases_email(self) -> None:
        user = UserCreate(name="Sharath", email="SHARATH@EXAMPLE.COM")
        assert user.email == "sharath@example.com"
