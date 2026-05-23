import pytest
from httpx import ASGITransport, AsyncClient
from faker import Faker
from app.main import app, clear_db_for_tests

faker = Faker()

@pytest.fixture(autouse=True)
def clean_state():
    """Очищает in-memory БД перед и после каждого теста"""
    clear_db_for_tests()
    yield
    clear_db_for_tests()

@pytest.mark.asyncio
async def test_create_user_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        payload = {
            "username": faker.user_name(),
            "age": faker.random_int(min=19, max=60),
            "email": faker.email(),
            "password": "SecurePass123",
            "phone": faker.phone_number()
        }
        resp = await client.post("/users", json=payload)
        assert resp.status_code == 201
        data = resp.json()
        assert data["id"] == 1
        assert data["username"] == payload["username"]

@pytest.mark.asyncio
async def test_get_existing_user():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        # Создаём
        await client.post("/users", json={"username": "test", "age": 25, "email": "t@e.com", "password": "password123"})
        # Получаем
        resp = await client.get("/users/1")
        assert resp.status_code == 200
        assert resp.json()["username"] == "test"

@pytest.mark.asyncio
async def test_get_non_existing_user():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/users/9999")
        assert resp.status_code == 404

@pytest.mark.asyncio
async def test_delete_existing_user():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        await client.post("/users", json={"username": "del", "age": 30, "email": "d@e.com", "password": "password123"})
        resp = await client.delete("/users/1")
        assert resp.status_code == 204

@pytest.mark.asyncio
async def test_delete_non_existing_user():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.delete("/users/9999")
        assert resp.status_code == 404