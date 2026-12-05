import datetime
from pathlib import Path

from app.core.config import settings
from app.core.redis import redis_client as r
from app.custom_exceptions.invalid_refresh_token_exception import InvalidRefreshTokenException
from app.custom_exceptions.invalid_session_data_exception import InvalidSessionDataException
from app.custom_exceptions.redis_exception import RedisException
from app.custom_exceptions.refresh_session_not_found_exception import RefreshSessionNotFoundException
from app.custom_exceptions.refresh_session_revoked_exception import RefreshSessionRevokedException
from app.custom_exceptions.refresh_token_reuse_exception import RefreshTokenReuseException
from app.custom_exceptions.invalid_redis_session_state_exception import InvalidRedisSessionStateException
from redis.exceptions import RedisError

from app.core.helpers.hash_refresh_secret import hash_refresh_secret

BASE_DIR = Path(__file__).resolve().parents[2]
SCRIPT_PATH = BASE_DIR / "scripts" / "redis_logout.lua"

script_source = SCRIPT_PATH.read_text(encoding="utf-8")
logout_session = r.register_script(script_source)


async def invalidate_redis_session(session_id: str, secret: str) -> None:
    presented_hash = hash_refresh_secret(secret)
    session_key = f"refresh_session:{session_id}"
    used_tokens_key = f"refresh_used:{session_id}"

    ttl_seconds = int(
        datetime.timedelta(days=settings.refresh_token_expire_days).total_seconds()
    )

    redis_result_mapping = {
        "INVALID TOKEN": InvalidRefreshTokenException,
        "TOKEN REUSE": RefreshTokenReuseException,
        "SESSION_NOT_FOUND": RefreshSessionNotFoundException,
        "SESSION_ALREADY_REVOKED": RefreshSessionRevokedException,
        "INVALID SESSION": RefreshSessionRevokedException,
        "SESSION_TOKEN_HASH_MISSING": InvalidSessionDataException,
    }

    internal_error_results = {
        "INVALID_SESSION_KEY",
        "INVALID_USED_TOKENS_KEY",
        "INVALID PRESENTED HASH",
        "INVALID TTL VAL",
        "INVALID_SESSION_KEY_TYPE",
        "INVALID_USED_TOKENS_KEY_TYPE",
    }

    try:
        result = await logout_session(
            keys=[session_key, used_tokens_key],
            args=[presented_hash, ttl_seconds],
        )
    except RedisError as exc:
        raise RedisException("Refresh session logout failed") from exc

    if result == "SESSION_REVOKED_SUCCESSFULLY":
        return

    exception_class = redis_result_mapping.get(result)

    if exception_class is not None:
        raise exception_class()

    if result in internal_error_results:
        raise InvalidRedisSessionStateException(
            f"Invalid Redis logout state: {result}"
        )

    raise InvalidRedisSessionStateException(f"Unexpected Redis logout result: {result}")