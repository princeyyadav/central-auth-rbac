import pytest_asyncio
import pytest
import uuid

from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession, create_async_engine

import app.models
from app.core.db import Base
from app.main import app
from app.core.db import get_db
from app.core.security import create_access_token

from pydantic import EmailStr
from datetime import timedelta

TEST_DATABASE_URL = "postgresql+asyncpg://auth_user:auth_password@localhost:5432/auth_test_db"


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=True)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()

@pytest_asyncio.fixture(scope="function")
async def db_session(test_engine):
    TestSessionLocal = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with TestSessionLocal() as session:
        yield session

@pytest_asyncio.fixture
async def client(db_session):

    # setup
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        ) as client:
        yield client

    # teardown
    app.dependency_overrides.clear()

@pytest_asyncio.fixture
async def user_factory(client: AsyncClient):
    async def _create_user(email: EmailStr | None = None, password: str = "StrongPassword@123"):
        if not email:
            email = f"user_{uuid.uuid4().hex[:8]}@test.com"

        user = {
            "email": email,
            "password": password,
        }
        signup_response = await client.post("/auth/signup", json=user)
        assert signup_response.status_code == 201

        login_response = await client.post("/auth/login", json=user)
        assert login_response.status_code == 200
        tokens = login_response.json()

        return {
            "user_id": signup_response.json()["id"],
            "email": email,
            "password": password,
            "access_token": tokens["access_token"],
            "refresh_token": tokens["refresh_token"],
        }
    
    return _create_user

@pytest.fixture
def expired_access_token():

    def _create(user_id: uuid.UUID, expires_delta: timedelta):
        return create_access_token(
            user_id=user_id,
            expires_delta=expires_delta
        )
    return _create




