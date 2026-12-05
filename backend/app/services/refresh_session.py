from app.core.helpers.extract_refresh_token import extract_refresh_token
from app.core.helpers.rotate_refresh_session import (
    rotate_refresh_session as rotate_refresh_session_helper,
)
from app.core.security.jwt import create_access_token
from app.custom_exceptions.invalid_refresh_token_exception import (
    InvalidRefreshTokenException,
)


async def rotate_refresh_session(refresh_token: str) -> tuple[str, str]:
    if not refresh_token:
        raise InvalidRefreshTokenException()

    session_id, secret = extract_refresh_token(refresh_token)

    new_refresh_token, user_id, school_id = await rotate_refresh_session_helper(
        session_id,
        secret,
    )

    access_token = create_access_token(
        admin_user_id=user_id,
        admin_school_id=school_id,
    )

    return new_refresh_token, access_token
