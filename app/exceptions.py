from fastapi import Request
from fastapi.responses import JSONResponse
from app.schemas import ErrorResponse

# Задание 10.1: Пользовательские исключения
class CustomExceptionA(Exception):
    def __init__(self, detail: str = "Условие A не выполнено"):
        self.detail = detail

class CustomExceptionB(Exception):
    def __init__(self, detail: str = "Ресурс не найден (Ошибка B)"):
        self.detail = detail

# Задание 10.1: Обработчики исключений
async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=400,
        content=ErrorResponse(detail=exc.detail).model_dump()
    )

async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=404,
        content=ErrorResponse(detail=exc.detail).model_dump()
    )