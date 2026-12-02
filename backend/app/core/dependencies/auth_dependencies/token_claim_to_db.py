from app.core.dependencies.auth_dependencies.extract_access_token import (
    parse_access_token,
)
from app.core.dependencies.session_generator import get_session
from app.custom_exceptions.auth_service_unavailable_exception import (
    AuthServiceUnavailableException,
)
from app.models.user import User
from app.schemas.access_token_claims import AccessTokenClaims
from app.schemas.authenticated_admin import AuthenticatedAdmin
from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession


async def verify_token_claims_to_db(
    claims: AccessTokenClaims = Depends(parse_access_token),
    session: AsyncSession = Depends(get_session),
) -> AuthenticatedAdmin:
    try:
        async with session.begin():
            stmt = select(User).where(
                User.id == claims.user_id,
                User.school_id == claims.school_id,
            )
            res = await session.execute(stmt)
            user: User | None = res.scalar_one_or_none()
    except SQLAlchemyError as exc:
        raise AuthServiceUnavailableException(
            message="Authentication service is currently unavailable"
        ) from exc

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token claims",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return AuthenticatedAdmin(user_id=user.id, school_id=user.school_id)
