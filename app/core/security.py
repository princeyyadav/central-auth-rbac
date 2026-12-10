import hashlib
import jwt
import uuid

from datetime import datetime, timedelta, timezone

from pwdlib import PasswordHash
from app.core.config import settings
from app.core.exceptions import InvalidAccessTokenError, InvalidRefreshTokenError

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)

def create_jwt_token(user_id: uuid.UUID, token_type:str, expires_delta: timedelta) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
        "jti": str(uuid.uuid4())
    }

    return jwt.encode(
        payload,
        key = settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

def create_access_token(user_id: uuid.UUID, expires_delta: timedelta | None = None):
    return create_jwt_token(
        user_id = user_id,
        token_type="access",
        expires_delta=expires_delta or timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    )

def create_refresh_token(user_id: uuid.UUID):
    return create_jwt_token(
        user_id=user_id,
        token_type="refresh",
        expires_delta=timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    )

def hash_refresh_token(token: str):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def decode_access_token(token: str):
    payload = jwt.decode(
        jwt=token,
        key=settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM]
    )
    if payload.get("type") != "access":
        raise InvalidAccessTokenError()
    return payload

def decode_refresh_token(token:str) -> dict:
    try:
        payload = jwt.decode(
            jwt=token,
            key=settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except jwt.ExpiredSignatureError:
        raise InvalidRefreshTokenError(internal_detail="Refresh token expired")
    except jwt.InvalidTokenError:
        raise InvalidRefreshTokenError(internal_detail="Invalid refresh token")
    
    if payload.get("type") != "refresh":
        raise InvalidRefreshTokenError(internal_detail="Refresh token type mismatch")
    return payload


if __name__ == "__main__":
    password = "my-secret-password"
    hashed_password = hash_password(password)

    print(hashed_password)
    print(verify_password(password, hashed_password))
    print(verify_password("wrong-password", hashed_password))
    print(hash_password(password)) # hashed password is different for same password due to random salt

    access_token = create_access_token(uuid.UUID("1c99a2aa-c39d-4fa9-bf32-5bddb1551e35"))
    refresh_token = create_refresh_token(uuid.UUID("1c99a2aa-c39d-4fa9-bf32-5bddb1551e35"))
    print(access_token)
    print("Refresh token:", refresh_token)

    hashed_token = hash_refresh_token(refresh_token)
    print(f"Hashed token: {hashed_token}")
    print("Length:", len(hashed_token))

    access_token_payload = decode_access_token(access_token)
    print(access_token_payload)