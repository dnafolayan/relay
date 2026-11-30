from app.custom_exceptions.invalid_refresh_token_exception import (
    InvalidRefreshTokenException,
)


def extract_refresh_token(refresh_token: str) -> tuple[str, str]:
    try:
        session_id, secret = refresh_token.split(".", 1)
    except ValueError:
        raise InvalidRefreshTokenException()

    if not session_id or not secret:
        raise InvalidRefreshTokenException()

    return session_id, secret
