from app.core.security.jwt import decode_access_token
from app.custom_exceptions.jwt_decode_exception import JwtDecodeException
from app.schemas.access_token_claims import AccessTokenClaims
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def parse_access_token(token: str = Depends(oauth2_scheme)) -> AccessTokenClaims:
    try:
        payload = decode_access_token(token)

        user_id = payload.get("sub")
        school_id = payload.get("school_id")

        if user_id is None or school_id is None:
            raise JwtDecodeException("Token is missing required claims")

        try:
            user_id = int(user_id)
            school_id = int(school_id)
        except (ValueError, TypeError) as exc:
            raise JwtDecodeException("Invalid token claims") from exc

        return AccessTokenClaims(user_id=user_id, school_id=school_id)
    except JwtDecodeException as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        )
