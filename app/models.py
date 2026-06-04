# models.py
# Pydantic models define the shape of data in and out of the API.
# FastAPI uses these for automatic validation and OpenAPI docs.

from pydantic import BaseModel, EmailStr, field_validator


class UserCreate(BaseModel):
    """Data required to create a new user — comes IN from request body."""
    name: str
    email: str

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must not be empty")
        return v.strip()

    @field_validator("email")
    @classmethod
    def email_must_be_valid(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("invalid email address")
        return v.lower().strip()


class UserResponse(BaseModel):
    """Data returned to the client — goes OUT in response."""
    id: int
    name: str
    email: str

    model_config = {"from_attributes": True}
