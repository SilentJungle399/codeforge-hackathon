"""HTTP request models shared by the API routes."""

from pydantic import BaseModel, EmailStr, Field


class RegisterBody(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=200)
    full_name: str = Field(min_length=1, max_length=200)


class LoginBody(BaseModel):
    email: EmailStr
    password: str


class ApplicationBody(BaseModel):
    product_id: str | None = None
    application_id: str | None = None


class AnswersBody(BaseModel):
    answers: dict[str, object]
    current_stage_id: str | None = None
    completed_stage_ids: list[str] | None = None
