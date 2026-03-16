from pydantic import BaseModel, EmailStr, Field
from typing import Optional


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
