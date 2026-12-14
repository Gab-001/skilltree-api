from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from app.core.security_config import get_security_settings


password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(
    password: str,
    hashed_password: str,
) -> bool:

    return password_hasher.verify(
        password,
        hashed_password,
    )


def create_access_token(user_id: int) -> str:

    settings = get_security_settings()

    now = datetime.now(timezone.utc)

    expiration = now + timedelta(
        minutes=settings.access_token_expire_minutes
    )

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": expiration,
        "type": "access",
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key.get_secret_value(),
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> int:

    settings = get_security_settings()

    payload = jwt.decode(
        token,
        settings.jwt_secret_key.get_secret_value(),
        algorithms=[settings.jwt_algorithm],
        options={
            "require": ["sub", "iat", "exp", "type"]
        },
    )

    if payload["type"] != "access":
        raise InvalidTokenError("Tipo de token invalido")

    try:
        user_id = int(payload["sub"])

        if user_id <= 0:
            raise ValueError

    except (ValueError, TypeError):
        raise InvalidTokenError(
            "Identificador de usuario invalido"
        ) from None

    return user_id
