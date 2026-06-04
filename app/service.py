# service.py
# Business logic layer.
# Router calls service. Service does the work.
# In-memory store simulates a database for this demo.

from app.models import UserCreate, UserResponse


class UserNotFoundError(Exception):
    """Raised when a user with the given ID does not exist."""
    pass


class UsersService:
    def __init__(self) -> None:
        # In-memory store — replace with database in real project
        self._users: dict[int, UserResponse] = {}
        self._next_id: int = 1

    def create(self, data: UserCreate) -> UserResponse:
        user = UserResponse(id=self._next_id, name=data.name, email=data.email)
        self._users[self._next_id] = user
        self._next_id += 1
        return user

    def get_all(self) -> list[UserResponse]:
        return list(self._users.values())

    def get_by_id(self, user_id: int) -> UserResponse:
        if user_id not in self._users:
            raise UserNotFoundError(f"User {user_id} not found")
        return self._users[user_id]

    def delete(self, user_id: int) -> None:
        if user_id not in self._users:
            raise UserNotFoundError(f"User {user_id} not found")
        del self._users[user_id]

    def clear(self) -> None:
        """Used in tests to reset state between test cases."""
        self._users = {}
        self._next_id = 1
