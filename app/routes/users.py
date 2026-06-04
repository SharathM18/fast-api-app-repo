# routers/users.py
# HTTP layer only. No business logic here.
# Router receives request → calls service → returns response.

from fastapi import APIRouter, HTTPException, status

from app.models import UserCreate, UserResponse
from app.service import UserNotFoundError, UsersService

router = APIRouter(prefix="/users", tags=["users"])

# Single service instance shared across requests
# In real project use dependency injection with FastAPI Depends()
_service = UsersService()


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(data: UserCreate) -> UserResponse:
    """Create a new user. Returns 201 with created user."""
    return _service.create(data)


@router.get("/", response_model=list[UserResponse])
def get_users() -> list[UserResponse]:
    """Return all users."""
    return _service.get_all()


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int) -> UserResponse:
    """Return one user by ID. Returns 404 if not found."""
    try:
        return _service.get_by_id(user_id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int) -> None:
    """Delete a user. Returns 204 on success, 404 if not found."""
    try:
        _service.delete(user_id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


def get_service() -> UsersService:
    """Expose service for test access."""
    return _service
