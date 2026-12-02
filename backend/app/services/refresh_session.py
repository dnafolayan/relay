import datetime
from pathlib import Path

from app.core.config import settings
from app.core.helpers.extract_refresh_token import extract_refresh_token
from app.core.helpers.hash_refresh_secret import hash_refresh_secret
from app.core.redis import redis_client as r
from app.core.security.jwt import create_access_token
from app.core.utilities.rotate_refresh_token_val import rotate_refresh_token_val

# custom exception imports
from app.custom_exceptions.invalid_refresh_token_exception import (
    InvalidRefreshTokenException,
)
from app.custom_exceptions.invalid_session_data_exception import (
    InvalidSessionDataException,
)
from app.custom_exceptions.redis_exception import RedisException
from app.custom_exceptions.refresh_session_not_found_exception import (
    RefreshSessionNotFoundException,
)
from app.custom_exceptions.refresh_session_revoked_exception import (
    RefreshSessionRevokedException,
)
from app.custom_exceptions.refresh_token_reuse_exception import (
    RefreshTokenReuseException,
)
from redis.exceptions import RedisError

BASE_DIR = Path(__file__).resolve().parents[1]
SCRIPT_PATH = BASE_DIR / "scripts" / "redis_token_rotation.lua"

script_source = SCRIPT_PATH.read_text(encoding="utf-8")
rotate_refresh_token = r.register_script(script_source)


async def rotate_refresh_session(refresh_token: str) -> tuple[str, str]:
    if not refresh_token:
        raise InvalidRefreshTokenException()

    redis_result_mapping = {
        "TOKEN REUSE": RefreshTokenReuseException,
        "INVALID TOKEN": InvalidRefreshTokenException,
        "SESSION_NOT_FOUND": RefreshSessionNotFoundException,
        "SESSION_REVOKED": RefreshSessionRevokedException,
        "INVALID_SESSION_DATA": InvalidSessionDataException,
    }

    session_id, secret = extract_refresh_token(refresh_token)
    presented_hash = hash_refresh_secret(secret)

    new_refresh_token, new_hash = rotate_refresh_token_val(session_id)

    session_key = f"refresh_session:{session_id}"
    used_tokens_key = f"refresh_used:{session_id}"

    ttl_seconds = int(
        datetime.timedelta(days=settings.refresh_token_expire_days).total_seconds()
    )

    try:
        result = await rotate_refresh_token(
            keys=[session_key, used_tokens_key],
            args=[presented_hash, new_hash, ttl_seconds],
        )
    except RedisError as exc:
        raise RedisException("Refresh token rotation failed") from exc

    if (
        isinstance(result, list)
        and len(result) == 3
        and result[0] == "ROTATION SUCCESS"
    ):
        user_id, school_id = int(result[1]), int(result[2])
        access_token = create_access_token(user_id, school_id)

        return (new_refresh_token, access_token)

    exception_class = redis_result_mapping.get(result)

    if exception_class is None:
        raise RedisException(f"Unexpected refresh rotation result: {result}")

    raise exception_class()
