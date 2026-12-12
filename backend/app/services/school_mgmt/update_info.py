from app.custom_exceptions.database_operation_exception import (
    DatabaseOperationException,
)
from app.custom_exceptions.school_already_exists_exception import (
    SchoolAlreadyExistsException,
)
from app.custom_exceptions.school_not_found_exception import (
    SchoolNotFoundException,
)
from app.custom_exceptions.school_phone_number_already_exists_exception import (
    SchoolPhoneNumberAlreadyExistsException,
)
from app.models.school import School
from app.models.user import User
from app.schemas.authenticated_admin import AuthenticatedAdmin
from app.schemas.school_info import SchoolInfoSchema, SchoolInfoUpdateSchema
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession


def normalize_name(value: str) -> str:
    return " ".join(value.split())


def normalize_email(value: str) -> str:
    return value.strip().lower()


def normalize_phone_number(value: str) -> str:
    return " ".join(value.split())


async def update_school_info(
    session: AsyncSession,
    claims: AuthenticatedAdmin,
    update_data: SchoolInfoUpdateSchema,
) -> SchoolInfoSchema:
    normalized_values = update_data.model_dump(exclude_unset=True)

    if "name" in normalized_values:
        normalized_values["name"] = normalize_name(normalized_values["name"])
    if "email" in normalized_values:
        normalized_values["email"] = normalize_email(normalized_values["email"])
    if "phone_number" in normalized_values:
        normalized_values["phone_number"] = normalize_phone_number(
            normalized_values["phone_number"]
        )

    try:
        async with session.begin():
            stmt = (
                select(School)
                .join(User, User.school_id == School.id)
                .where(
                    User.id == claims.user_id,
                    School.id == claims.school_id,
                )
            )

            school: School | None = (await session.execute(stmt)).scalar_one_or_none()

            if not school:
                raise SchoolNotFoundException(school_id=claims.school_id)

            for key, value in normalized_values.items():
                setattr(school, key, value)

            await session.flush()
            await session.refresh(school)

            return SchoolInfoSchema.model_validate(school)
    except IntegrityError as exc:
        constraint_name = getattr(exc.orig, "constraint_name", None)

        if constraint_name == "schools_email_key":
            raise SchoolAlreadyExistsException(
                email=normalized_values.get("email", school.email),
                message="School email is already registered",
            ) from exc
        if constraint_name == "schools_phone_number_key":
            raise SchoolPhoneNumberAlreadyExistsException(
                phone_number=normalized_values.get("phone_number", school.phone_number),
                email=normalized_values.get("email", school.email),
            ) from exc

        raise DatabaseOperationException("Database integrity error") from exc
    except SQLAlchemyError as exc:
        raise DatabaseOperationException("Database error occurred") from exc
