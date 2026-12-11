from app.custom_exceptions.database_operation_exception import (
    DatabaseOperationException,
)
from app.custom_exceptions.school_not_found_exception import SchoolNotFoundException
from app.models.school import School
from app.models.user import User
from app.schemas.authenticated_admin import AuthenticatedAdmin
from app.schemas.school_info import SchoolInfoSchema
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession


async def retrieve_school_info(
    session: AsyncSession, claims: AuthenticatedAdmin
) -> SchoolInfoSchema:
    try:
        stmt = (
            select(School)
            .join(User, User.school_id == School.id)
            .where(
                User.id == claims.user_id,
                School.id == claims.school_id,
            )
        )

        school: School | None = (await session.execute(stmt)).scalar_one_or_none()
    except SQLAlchemyError as exc:
        raise DatabaseOperationException("Database error occurred") from exc

    if not school:
        raise SchoolNotFoundException(school_id=claims.school_id)

    return SchoolInfoSchema.model_validate(school)
