import hashlib
import secrets


def rotate_refresh_token_val(session_id: str) -> tuple[str, str]:
    secret = secrets.token_urlsafe(32)

    refresh_token = f"{session_id}.{secret}"
    token_hash = hashlib.sha256(secret.encode("utf-8")).hexdigest()

    return refresh_token, token_hash
