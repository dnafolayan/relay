from app.core.helpers.extract_refresh_token import extract_refresh_token
from app.core.helpers.invalidate_redis_session import invalidate_redis_session
from app.custom_exceptions.invalid_refresh_token_exception import (
    InvalidRefreshTokenException,
)


async def logout(refresh_token: str) -> None:
    if not refresh_token:
        raise InvalidRefreshTokenException()

    session_id, secret = extract_refresh_token(refresh_token)
    await invalidate_redis_session(session_id, secret)
