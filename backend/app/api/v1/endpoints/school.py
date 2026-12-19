from app.core.dependencies.auth_dependencies.token_claim_to_db import (
    verify_token_claims_to_db,
)
from app.core.dependencies.session_generator import get_session
from app.schemas.admin_info import AdminInfoSchema
from app.schemas.authenticated_admin import AuthenticatedAdmin
from app.schemas.school_info import SchoolInfoSchema, SchoolInfoUpdateSchema
from app.services.school_mgmt.retrieve_admins import retrieve_admins
from app.services.school_mgmt.retrieve_info import retrieve_school_info
from app.services.school_mgmt.update_info import update_school_info
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["School Management"])


@router.get(
    "/info",
    response_model=SchoolInfoSchema,
    status_code=status.HTTP_200_OK,
)
async def get_school_info_endpoint(
    current_admin: AuthenticatedAdmin = Depends(verify_token_claims_to_db),
    session: AsyncSession = Depends(get_session),
) -> SchoolInfoSchema:
    return await retrieve_school_info(session=session, claims=current_admin)


@router.patch(
    "/info",
    response_model=SchoolInfoSchema,
    status_code=status.HTTP_200_OK,
)
async def update_school_info_endpoint(
    update_data: SchoolInfoUpdateSchema,
    current_admin: AuthenticatedAdmin = Depends(verify_token_claims_to_db),
    session: AsyncSession = Depends(get_session),
) -> SchoolInfoSchema:
    return await update_school_info(
        session=session,
        claims=current_admin,
        update_data=update_data,
    )


@router.get(
    "/admins", response_model=list[AdminInfoSchema], status_code=status.HTTP_200_OK
)
async def get_school_admins_endpoint(
    current_admin: AuthenticatedAdmin = Depends(verify_token_claims_to_db),
    session: AsyncSession = Depends(get_session),
) -> list[AdminInfoSchema]:
    return await retrieve_admins(session=session, claims=current_admin)
