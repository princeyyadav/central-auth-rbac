import pytest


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


