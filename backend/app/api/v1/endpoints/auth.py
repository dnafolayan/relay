from app.core.config import settings
from app.core.dependencies.auth_dependencies.token_claim_to_db import (
    verify_token_claims_to_db,
)
from app.core.dependencies.session_generator import get_session
from app.custom_exceptions.invalid_refresh_token_exception import (
    InvalidRefreshTokenException,
)
from app.schemas.authenticated_admin import AuthenticatedAdmin
from app.schemas.login import LoginRequest, LoginResponse
from app.schemas.logout import LogoutResponse
from app.schemas.school_reg import SchoolRegResponse, SchoolRegSchema
from app.services.login import login as login_service
from app.services.logout import logout as logout_service
from app.services.refresh_session import rotate_refresh_session
from app.services.register_school import register_school
from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

router = APIRouter(tags=["Authentication"])


@router.post(
    "/register-school",
    response_model=SchoolRegResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_school_endpoint(
    reg_data: SchoolRegSchema, session: AsyncSession = Depends(get_session)
):
    return await register_school(reg_data, session)


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
)
async def login_endpoint(
    login_data: LoginRequest,
    res: Response,
    session: AsyncSession = Depends(get_session),
):
    result = await login_service(login_data, session)

    res.set_cookie(
        key="refresh_token",
        value=result.refresh_token,
        max_age=settings.refresh_token_expire_days * 86400,
        httponly=True,
        samesite="lax",
        secure=settings.app_description == "production",
        path="/api/v1/auth",
    )

    return LoginResponse(access_token=result.access_token, token_type="bearer")


@router.post(
    "/refresh",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
)
async def refresh_session_endpoint(
    req: Request,
    res: Response,
):
    refresh_token = req.cookies.get("refresh_token")

    if not refresh_token:
        raise InvalidRefreshTokenException()

    new_refresh_token, access_token = await rotate_refresh_session(refresh_token)
    res.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        max_age=settings.refresh_token_expire_days * 86400,
        httponly=True,
        samesite="lax",
        secure=settings.app_env == "production",
        path="/api/v1/auth",
    )

    return LoginResponse(access_token=access_token, token_type="bearer")


@router.post(
    "/logout",
    response_model=LogoutResponse,
    status_code=status.HTTP_200_OK,
)
async def logout_endpoint(req: Request, res: Response):
    refresh_token = req.cookies.get("refresh_token")

    if not refresh_token:
        return LogoutResponse(
            message="No refresh token found. User is already logged out."
        )

    await logout_service(refresh_token)

    res.delete_cookie(
        key="refresh_token",
        httponly=True,
        samesite="lax",
        secure=settings.app_env == "production",
        path="/api/v1/auth",
    )

    res.headers["Cache-Control"] = "no-store"

    return LogoutResponse(message="Successfully logged out")


@router.get("/me", status_code=status.HTTP_200_OK)
async def get_current_user(
    current_admin: AuthenticatedAdmin = Depends(verify_token_claims_to_db),
):
    return current_admin
