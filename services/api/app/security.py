"""Password hashing and short-lived bearer token helpers."""

import hashlib
import hmac
import secrets
import time
import uuid

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from .config import settings
from .db import get_db
from .models import Customer

PASSWORD_ITERATIONS = 310_000
bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, PASSWORD_ITERATIONS
    )
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, digest_hex = stored_hash.split("$")
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            bytes.fromhex(salt_hex),
            PASSWORD_ITERATIONS,
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except ValueError:
        return False


def issue_token(customer_id: str) -> str:
    expires_at = int(time.time()) + settings.auth_token_ttl_minutes * 60
    payload = f"{customer_id}.{expires_at}"
    signature = hmac.new(
        settings.auth_secret.encode(), payload.encode(), hashlib.sha256
    ).hexdigest()
    return f"{payload}.{signature}"


def token_customer(token: str) -> str | None:
    try:
        customer_id, expires_at, signature = token.rsplit(".", 2)
        payload = f"{customer_id}.{expires_at}"
        expected_signature = hmac.new(
            settings.auth_secret.encode(), payload.encode(), hashlib.sha256
        ).hexdigest()
        if int(expires_at) < time.time():
            return None
        if not hmac.compare_digest(signature, expected_signature):
            return None
        return customer_id
    except (ValueError, TypeError):
        return None


async def current_customer(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: AsyncSession = Depends(get_db),
) -> Customer:
    customer_id = token_customer(credentials.credentials) if credentials else None
    customer = await db.get(Customer, customer_id) if customer_id else None
    if not customer:
        raise HTTPException(401, "Authentication required")
    return customer


def new_id() -> str:
    return str(uuid.uuid4())
