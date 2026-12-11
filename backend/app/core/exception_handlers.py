from app.core.config import settings
from app.custom_exceptions.auth_service_unavailable_exception import (
    AuthServiceUnavailableException,
)
from app.custom_exceptions.database_operation_exception import (
    DatabaseOperationException,
)
from app.custom_exceptions.invalid_login_exception import InvalidLoginException
from app.custom_exceptions.invalid_redis_session_state_exception import (
    InvalidRedisSessionStateException,
)
from app.custom_exceptions.invalid_refresh_token_exception import (
    InvalidRefreshTokenException,
)
from app.custom_exceptions.invalid_session_data_exception import (
    InvalidSessionDataException,
)
from app.custom_exceptions.password_processing_exception import (
    PasswordProcessingException,
)
from app.custom_exceptions.redis_exception import RedisException
from app.custom_exceptions.refresh_session_not_found_exception import (
    RefreshSessionNotFoundException,
)
from app.custom_exceptions.refresh_session_revoked_exception import (
    RefreshSessionRevokedException,
)
from app.custom_exceptions.refresh_token_reuse_exception import (
    RefreshTokenReuseException,
)
from app.custom_exceptions.school_admin_already_exists import (
    SchoolAdminAlreadyExistsException,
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
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


def revoke_refresh_cookie(res: JSONResponse) -> JSONResponse:
    res.delete_cookie(
        key="refresh_token",
        httponly=True,
        samesite="lax",
        secure=settings.app_env == "production",
        path="/api/v1/auth",
    )
    res.headers["Cache-Control"] = "no-store"
    return res


async def school_already_exists_handler(
    req: Request, exc: SchoolAlreadyExistsException
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": exc.message},
    )


async def school_phone_number_already_exists_handler(
    req: Request, exc: SchoolPhoneNumberAlreadyExistsException
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": exc.message},
    )


async def school_admin_already_exists_handler(
    req: Request, exc: SchoolAdminAlreadyExistsException
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": exc.message},
    )


async def password_processing_exception_handler(
    req: Request, exc: PasswordProcessingException
) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": exc.message},
    )


async def invalid_login_exception_handler(
    req: Request, exc: InvalidLoginException
) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"detail": exc.message},
    )


async def auth_service_unavailable_exception_handler(
    req: Request, exc: AuthServiceUnavailableException
) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"detail": exc.message},
    )


async def redis_exception_handler(req: Request, exc: RedisException) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": exc.message})


async def invalid_refresh_token_exception_handler(
    req: Request, exc: InvalidRefreshTokenException
) -> JSONResponse:
    response = JSONResponse(
        status_code=401,
        content={"detail": exc.message},
    )
    return revoke_refresh_cookie(response)


async def invalid_session_data_exception_handler(
    req: Request, exc: InvalidSessionDataException
) -> JSONResponse:
    response = JSONResponse(
        status_code=401,
        content={"detail": exc.message},
    )
    return revoke_refresh_cookie(response)


async def refresh_session_not_found_exception_handler(
    req: Request, exc: RefreshSessionNotFoundException
) -> JSONResponse:
    response = JSONResponse(
        status_code=401,
        content={"detail": exc.message},
    )
    return revoke_refresh_cookie(response)


async def refresh_session_revoked_exception_handler(
    req: Request, exc: RefreshSessionRevokedException
) -> JSONResponse:
    response = JSONResponse(
        status_code=401,
        content={"detail": exc.message},
    )
    return revoke_refresh_cookie(response)


async def refresh_token_reuse_exception_handler(
    req: Request, exc: RefreshTokenReuseException
) -> JSONResponse:
    response = JSONResponse(
        status_code=401,
        content={"detail": exc.message},
    )
    return revoke_refresh_cookie(response)


async def invalid_redis_session_state_exception_handler(
    req: Request, exc: InvalidRedisSessionStateException
) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"detail": exc.message},
    )


async def database_operation_exception_handler(
    req: Request, exc: DatabaseOperationException
) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": exc.message})


async def school_not_found_exception_handler(
    req: Request, exc: SchoolNotFoundException
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": exc.message})


def register_exception_handlers(app: FastAPI):
    app.add_exception_handler(
        SchoolAlreadyExistsException, school_already_exists_handler
    )
    app.add_exception_handler(
        SchoolPhoneNumberAlreadyExistsException,
        school_phone_number_already_exists_handler,
    )
    app.add_exception_handler(
        SchoolAdminAlreadyExistsException, school_admin_already_exists_handler
    )
    app.add_exception_handler(
        PasswordProcessingException, password_processing_exception_handler
    )
    app.add_exception_handler(InvalidLoginException, invalid_login_exception_handler)
    app.add_exception_handler(
        AuthServiceUnavailableException, auth_service_unavailable_exception_handler
    )
    app.add_exception_handler(RedisException, redis_exception_handler)
    app.add_exception_handler(
        InvalidRefreshTokenException, invalid_refresh_token_exception_handler
    )
    app.add_exception_handler(
        InvalidSessionDataException, invalid_session_data_exception_handler
    )
    app.add_exception_handler(
        RefreshSessionNotFoundException, refresh_session_not_found_exception_handler
    )
    app.add_exception_handler(
        RefreshSessionRevokedException, refresh_session_revoked_exception_handler
    )
    app.add_exception_handler(
        RefreshTokenReuseException, refresh_token_reuse_exception_handler
    )
    app.add_exception_handler(
        InvalidRedisSessionStateException, invalid_redis_session_state_exception_handler
    )
    app.add_exception_handler(
        DatabaseOperationException, database_operation_exception_handler
    )
    app.add_exception_handler(
        SchoolNotFoundException, school_not_found_exception_handler
    )
