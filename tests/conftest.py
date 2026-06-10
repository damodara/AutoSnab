import asyncio

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import AsyncSessionLocal, Base, engine, get_db
from app.dependencies import get_current_user
from app.main import app

# Create test database
# Use 'cadastre_db' as hostname to connect to the database container
TEST_DATABASE_URL = (
    "postgresql+asyncpg://postgres:postgres@cadastre_db:5432/cadastre_db_test"
)
TEST_DATABASE_MAIN_URL = "postgresql://postgres:postgres@cadastre_db:5432/postgres"


def create_test_database_sync():
    """Create test database if it doesn't exist"""
    import psycopg2

    conn = psycopg2.connect(TEST_DATABASE_MAIN_URL)
    conn.autocommit = True
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'cadastre_db_test'")
    if cursor.fetchone() is None:
        cursor.execute("CREATE DATABASE cadastre_db_test")
    cursor.close()
    conn.close()


@pytest_asyncio.fixture(scope="session")
def event_loop():
    """Create event loop for the entire test session"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function", autouse=True)
async def initialize_test_database():
    create_test_database_sync()
    await asyncio.sleep(2)


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_db(test_engine):
    async_session = sessionmaker(
        test_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session


@pytest_asyncio.fixture(scope="function")
async def override_get_db(test_db):
    async def _override_get_db():
        yield test_db

    return _override_get_db


@pytest_asyncio.fixture(scope="function")
async def client(override_get_db):
    app.dependency_overrides[get_db] = override_get_db

    async def mock_get_current_user():
        return {"user_id": 1, "username": "testuser"}

    app.dependency_overrides[get_current_user] = mock_get_current_user

    transport = ASGITransport(app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
