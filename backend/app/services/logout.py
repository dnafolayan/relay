import datetime
from pathlib import Path

from app.core.config import settings
from app.core.helpers.extract_refresh_token import extract_refresh_token
from app.core.helpers.hash_refresh_secret import hash_refresh_secret
from app.core.redis import redis_client as r
from app.custom_exceptions.invalid_refresh_token_exception import (
    InvalidRefreshTokenException,
)
from app.custom_exceptions.redis_exception import RedisException
from redis.exceptions import RedisError

BASE_DIR = Path(__file__).resolve().parents[1]
SCRIPT_PATH = BASE_DIR / "scripts" / "redis_logout.lua"

script_source = SCRIPT_PATH.read_text(encoding="utf-8")
rotate_refresh_token = r.register_script(script_source)


async def logout(refresh_token: str) -> None:
    if not refresh_token:
        raise InvalidRefreshTokenException()

    session_id, secret = extract_refresh_token(refresh_token)
    presented_hash = hash_refresh_secret(secret)

    ttl_seconds = int(
        datetime.timedelta(days=settings.refresh_token_expire_days).total_seconds()
    )

    try:
        result = await rotate_refresh_token(
            keys=[f"refresh_session:{session_id}", f"refresh_used:{session_id}"],
            args=[presented_hash, ttl_seconds],
        )
    except RedisError as exc:
        raise RedisException("Logout failed") from exc
