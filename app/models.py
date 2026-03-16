from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, Annotated
from fastapi import Header
import re


class UserCreate(BaseModel):
    name: str = Field(..., description="Имя пользователя")
    email: EmailStr = Field(..., description="Email пользователя")
    age: Optional[int] = Field(
        None, gt=0, description="Возраст пользователя (должен быть положительным)"
    )
    is_subscribed: Optional[bool] = Field(None, description="Подписка на рассылку")


class LoginRequest(BaseModel):
    username: str
    password: str


class CommonHeaders(BaseModel):
    user_agent: str = Field(alias="user-agent")
    accept_language: str = Field(alias="accept-language")

    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, v: str) -> str:
        pattern = r"^[a-zA-Z]{2}(-[a-zA-Z]{2})?(,[a-zA-Z]{2}(-[a-zA-Z]{2})?(;q=[0-9]\.[0-9])?)*$"
        if not re.match(pattern, v):
            raise ValueError("Invalid Accept-Language format")
        return v
