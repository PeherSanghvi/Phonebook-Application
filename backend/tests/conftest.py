import asyncio
from typing import AsyncGenerator

import pytest
import pytest_asyncio
import sqlalchemy as sa
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from app.main import app
from app.database import Base, get_db

# Docker PostgreSQL
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5433/phonebook_test"


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        future=True,
    )

    async with engine.begin() as conn:
        # pg_trgm is required for the GIN trigram indexes added in the
        # performance migration.  Enable it in the test DB before create_all
        # so both production and test schemas stay in sync.
        await conn.execute(sa.text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    async with test_engine.connect() as connection:
        transaction = await connection.begin()

        session = AsyncSession(
            bind=connection,
            expire_on_commit=False,
            autoflush=False,
        )

        try:
            yield session
        finally:
            await session.close()
            await transaction.rollback()


@pytest_asyncio.fixture
async def client(db_session) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def sample_contact_data():
    return {
        "name": "Test User",
        "phone_number": "+14155552671",
        "email": "test@example.com",
        "address": "123 Test Street",
    }


@pytest.fixture
def sample_contact_data_2():
    return {
        "name": "Jane Doe",
        "phone_number": "+447911123456",
        "email": "jane@example.com",
        "address": "456 Test Avenue",
    }


@pytest.fixture
def invalid_phone_data():
    return {
        "name": "Invalid Phone",
        "phone_number": "not-a-phone",
        "email": "invalid@example.com",
    }


@pytest.fixture
def invalid_email_data():
    return {
        "name": "Invalid Email",
        "phone_number": "+14155552672",
        "email": "not-an-email",
    }