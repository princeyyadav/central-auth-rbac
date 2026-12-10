import pytest
from datetime import timedelta
from app.constants.error_codes import ErrorCode

from sqlalchemy import select
from app.models.refresh_sessions import RefreshSession

user = {
    "email": "test_email@test.com",
    "password": "12345678",
}

endpoints = {
    "signup": "/auth/signup"
}
@pytest.mark.asyncio
async def test_signup_success(client):
    result = await client.post(endpoints["signup"], json=user)

    assert result.status_code == 201
    data = result.json()

    assert data["email"] == user["email"]
    assert "id" in data
    assert "created_at" in data
    assert "password_hash" not in data

@pytest.mark.asyncio
async def test_signup_duplicate_email(client):
    user = {
        "email": "duplicate@test.com",
        "password": "12345678"
    }
    first_response = await client.post(endpoints["signup"], json=user)
    assert first_response.status_code == 201

    second_response = await client.post(endpoints["signup"], json=user)
    assert second_response.status_code == 409
    assert second_response.json() == {
        "error_code": "EMAIL_ALREADY_REGISTERED",
        "detail": "Email already registered"
    }

@pytest.mark.asyncio
async def test_signup_invalid_email(client):
    payload = {
        "email": "not_email@",
        "password": "1234456776"
    }
    response = await client.post(endpoints["signup"], json=payload)
    print(response.json())
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_signup_short_password(client):
    payload = {
        "email": "test@test.com",
        "password": "12345"
    }
    result = await client.post(endpoints["signup"], json=payload)
    assert result.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client, db_session):
    payload = {
        "email": "test@test.com",
        "password": "stringss"
    }
    response = await client.post(endpoints["signup"], json=payload)
    assert response.status_code == 201

    response = await client.post("/auth/login", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"

    result = await db_session.execute(select(RefreshSession))
    sessions = result.scalars().all()

    assert len(sessions) == 1
    assert sessions[0].user_id is not None
    assert sessions[0].token_hash != data["refresh_token"]


@pytest.mark.asyncio
async def test_login_invalid_email(client):
    payload = {
        "email": "test1@test.com",
        "password": "stringss"
    }
    response = await client.post("/auth/login", json=payload)
    assert response.status_code == 401
    assert response.json()["error_code"] == ErrorCode.INVALID_CREDENTIALS

@pytest.mark.asyncio
async def test_login_invalid_password(client):
    payload = {
        "email": "test@test.com",
        "password": "stringst"
    }
    response = await client.post("/auth/login", json=payload)
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_refresh_success(client):
    result = await client.post("/auth/login", json=user)
    assert result.status_code == 200
    data = result.json()
    assert "refresh_token" in data

    refresh_token = data["refresh_token"]
    result = await client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert result.status_code == 200
    data = result.json()
    assert "refresh_token" in data
    assert "access_token" in data
    assert data["refresh_token"] != refresh_token

@pytest.mark.asyncio
async def test_refresh_revoked_session(client):
    result = await client.post("/auth/login", json=user)
    assert result.status_code == 200
    data = result.json()
    assert "refresh_token" in data

    refresh_token = data["refresh_token"]
    result = await client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert result.status_code == 200
    data = result.json()
    assert "refresh_token" in data
    assert "access_token" in data

    result = await client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert result.status_code == 401
    assert result.json()["error_code"] == ErrorCode.INVALID_REFRESH_TOKEN

@pytest.mark.asyncio
async def test_refresh_successful_consecutive_refresh(client):
    result = await client.post("/auth/login", json=user)
    assert result.status_code == 200
    first_refresh_token = result.json()["refresh_token"]

    result = await client.post("/auth/refresh", json={"refresh_token": first_refresh_token})
    assert result.status_code == 200
    refresh_token = result.json()["refresh_token"]

    result = await client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert result.status_code == 200
    assert "refresh_token" in result.json()
    second_refresh_token = result.json()["refresh_token"]
    assert refresh_token != second_refresh_token # verifies rotation works repeatedly


@pytest.mark.asyncio
async def test_refresh_with_expired_refresh_token(client):
    pass

############# LOGOUT TESTCASES #####################
from app.constants.messages import AuthMessages

@pytest.mark.asyncio
async def test_logout_success(client):
    response = await client.post("/auth/login", json=user)
    assert response.status_code == 200
    result = response.json()

    refresh_token = result["refresh_token"]
    access_token = result["access_token"]
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    payload = {
        "refresh_token": refresh_token
    }
    response = await client.post("/auth/logout", json=payload, headers=headers)
    assert response.status_code == 200
    assert response.json()["message"] == AuthMessages.LOGOUT_SUCCESSFUL

@pytest.mark.asyncio
async def test_logout_revoked_refresh_session(client):
    response = await client.post("/auth/login", json=user)
    assert response.status_code == 200
    result = response.json()

    refresh_token = result["refresh_token"]
    access_token = result["access_token"]
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    payload = {
        "refresh_token": refresh_token
    }
    response = await client.post("/auth/logout", json=payload, headers=headers)
    assert response.status_code == 200
    assert response.json()["message"] == AuthMessages.LOGOUT_SUCCESSFUL

    # refresh session in payload is revoked now in the logout call above
    response = await client.post("/auth/logout", json=payload, headers=headers)
    assert response.status_code == 200
    assert response.json()["message"] == AuthMessages.SESSION_NOT_REVOKED

@pytest.mark.asyncio
async def test_logout_invalid_refresh_token(client):
    response = await client.post("/auth/login", json=user)
    assert response.status_code == 200
    result = response.json()

    refresh_token = "not-a-valid-jwt-string"
    access_token = result["access_token"]
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    payload = {
        "refresh_token": refresh_token
    }
    response = await client.post("/auth/logout", json=payload, headers=headers)
    assert response.status_code == 200
    assert response.json()["message"] == AuthMessages.SESSION_NOT_REVOKED

@pytest.mark.asyncio
async def test_logout_other_user_refresh_token(client, user_factory):
    user_a = await user_factory("user_a@test.com")
    user_b = await user_factory("user_b@test.com")

    headers= {
        "Authorization": f"Bearer {user_b["access_token"]}"
    }
    payload = {
        "refresh_token": user_a["refresh_token"]
    }
    result = await client.post("/auth/logout", json=payload, headers=headers)
    assert result.status_code == 200
    assert result.json()["message"] == AuthMessages.SESSION_NOT_REVOKED

@pytest.mark.asyncio
async def test_logout_without_authorization_header(client, user_factory):
    user = await user_factory()

    headers = {}
    payload = {
        "refresh_token": user["refresh_token"]
    }
    result = await client.post("/auth/logout", json=payload, headers=headers)
    assert result.status_code == 401

@pytest.mark.asyncio
async def test_logout_invalid_access_token(client, user_factory):
    user = await user_factory()

    headers = {
        "Authorization": f"Bearer invalid-access-token"
    }
    payload = {
        "refresh_token": user["refresh_token"]
    }
    result = await client.post("/auth/logout", json=payload, headers=headers)
    assert result.status_code == 401

@pytest.mark.asyncio
async def test_logout_expired_access_token(client, user_factory, expired_access_token):
    user = await user_factory()

    expired_token = expired_access_token(
        user_id=user["user_id"],
        expires_delta=timedelta(seconds=-1)
    )
    headers = {
        "Authorization": f"Bearer {expired_token}"
    }
    payload = {
        "refresh_token": user["refresh_token"]
    }
    result = await client.post("/auth/logout", json=payload, headers=headers)
    assert result.status_code == 401


@pytest.mark.asyncio
async def test_logout_missing_refresh_token(client, user_factory):
    user = await user_factory()

    headers = {
        "Authorization": f"Bearer {user["access_token"]}"
    }
    payload = {}
    result = await client.post("/auth/logout", json=payload, headers=headers)
    assert result.status_code == 422

@pytest.mark.asyncio
async def test_logout_empty_refresh_token(client, user_factory):
    user = await user_factory()

    headers = {
        "Authorization": f"Bearer {user["access_token"]}"
    }
    payload = {
        "refresh_token": ""
    }
    result = await client.post("/auth/logout", json=payload, headers=headers)
    assert result.status_code == 422

@pytest.mark.asyncio
async def test_refresh_post_logout(client, user_factory):
    user = await user_factory()

    headers = {
        "Authorization": f"Bearer {user["access_token"]}"
    }
    payload = {
        "refresh_token": user["refresh_token"]
    }
    result = await client.post("/auth/logout", json=payload, headers=headers)
    assert result.status_code == 200

    result = await client.post("/auth/refresh", json=payload)
    assert result.status_code == 401

@pytest.mark.asyncio
async def test_logout_from_different_refresh_session(client, user_factory):
    user = await user_factory("test_user@test.com")

    # user login from second device as well
    payload = {
        "email": user["email"],
        "password": user["password"]
    }
    login_response = await client.post("/auth/login", json = payload)
    assert login_response.status_code == 200

    # user logs out from first device
    headers = {
        "Authorization": f"Bearer {user["access_token"]}"
    }
    payload = {
        "refresh_token": user["refresh_token"]
    }
    result = await client.post("/auth/logout", json=payload, headers=headers)
    assert result.status_code == 200

    # Verify second device's refresh token is still valid
    payload = {
        "refresh_token": login_response.json()["refresh_token"]
    }
    result = await client.post("/auth/refresh", json=payload)
    assert result.status_code == 200

    # user logs out from second device
    headers = {
        "Authorization": f"Bearer {result.json()["access_token"]}"
    }
    payload = {
        "refresh_token": result.json()["refresh_token"]
    }
    result = await client.post("/auth/logout", json=payload, headers=headers)
    assert result.status_code == 200
    assert result.json()["message"] == AuthMessages.LOGOUT_SUCCESSFUL




    