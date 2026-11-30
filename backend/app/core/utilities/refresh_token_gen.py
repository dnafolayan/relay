import secrets
import uuid

from app.core.helpers.hash_refresh_secret import hash_refresh_secret


def gen_refresh_token() -> tuple[str, str]:
    """Return (refresh_token, secret_hash)"""

    session_id: str = str(uuid.uuid4())
    secret: str = secrets.token_urlsafe(32)

    refresh_token: str = f"{session_id}.{secret}"

    secret_hash: str = hash_refresh_secret(secret)

    return (refresh_token, secret_hash)
