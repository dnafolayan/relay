from app.core.helpers.extract_refresh_token import extract_refresh_token
from app.core.helpers.invalidate_redis_session import invalidate_redis_session


async def logout(refresh_token: str) -> None:
    session_id, secret = extract_refresh_token(refresh_token)
    await invalidate_redis_session(session_id, secret)
