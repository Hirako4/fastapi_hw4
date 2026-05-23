from pydantic import BaseModel, EmailStr, conint, constr
from typing import Optional

# Задание 10.2: Модель пользователя с валидацией
class User(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"

# Задание 10.1: Универсальная модель ответа об ошибке
class ErrorResponse(BaseModel):
    detail: str