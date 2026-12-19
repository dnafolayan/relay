from app.custom_exceptions.database_operation_exception import (
    DatabaseOperationException,
)
from app.models.user import User
from app.schemas.admin_info import AdminInfoSchema
from app.schemas.authenticated_admin import AuthenticatedAdmin
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload


async def retrieve_admins(
    session: AsyncSession, claims: AuthenticatedAdmin
) -> list[AdminInfoSchema]:
    try:
        stmt = (
            select(User)
            .options(selectinload(User.school))
            .where(User.school_id == claims.school_id)
        )

        admins: list[User] = (await session.execute(stmt)).scalars().all()
    except SQLAlchemyError as exc:
        raise DatabaseOperationException("Database error occurred") from exc

    return [AdminInfoSchema.model_validate(admin) for admin in admins]
