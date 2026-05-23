from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.schemas import User, ErrorResponse
from app.exceptions import (
    CustomExceptionA, CustomExceptionB,
    custom_exception_a_handler, custom_exception_b_handler
)
from app.database import engine, Base, SessionLocal
from app.models import Product
from contextlib import asynccontextmanager
from itertools import count
from threading import Lock

# --- Хранилище для Задания 11.2 (In-Memory) ---
db_users = {}
_user_id_counter = 0
_id_lock = Lock()

def next_user_id() -> int:
    global _user_id_counter
    with _id_lock:
        _user_id_counter += 1
        return _user_id_counter

def clear_db_for_tests():
    """Очищает состояние между тестами"""
    global db_users, _user_id_counter
    db_users.clear()
    _user_id_counter = 0

# --- Lifespan для инициализации БД ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Control Work 4", lifespan=lifespan)

# --- Задание 10.1: Регистрация обработчиков ---
app.exception_handler(CustomExceptionA)(custom_exception_a_handler)
app.exception_handler(CustomExceptionB)(custom_exception_b_handler)

# --- Задание 10.2: Кастомная обработка ошибок валидации ---
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = []
    for err in exc.errors():
        loc = " -> ".join(str(l) for l in err["loc"])
        errors.append(f"{loc}: {err['msg']}")
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(detail="Validation Error: " + "; ".join(errors)).model_dump()
    )

# --- Эндпоинты для Задания 10.1 ---
@app.get("/trigger-a")
def trigger_a():
    raise CustomExceptionA(detail="Проверка условия A не пройдена")

@app.get("/trigger-b/{item_id}")
def trigger_b(item_id: int):
    if item_id != 1:
        raise CustomExceptionB(detail=f"Ресурс {item_id} отсутствует в базе")
    return {"message": "Найдено"}

# --- Эндпоинт для Задания 10.2 ---
@app.post("/users/validate", response_model=User, status_code=201)
def validate_user(user: User):
    return user

# --- Эндпоинты для Задания 11.2 (In-Memory CRUD) ---
@app.post("/users", response_model=dict, status_code=201)
def create_user(user: User):
    user_id = next_user_id()
    db_users[user_id] = user.model_dump()
    return {"id": user_id, **db_users[user_id]}

@app.get("/users/{user_id}")
def get_user(user_id: int):
    if user_id not in db_users:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user_id, **db_users[user_id]}

@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int):
    if db_users.pop(user_id, None) is None:
        raise HTTPException(status_code=404, detail="User not found")
    return None