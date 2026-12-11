from app.api.v1.endpoints import auth, school
from fastapi import APIRouter

router = APIRouter(prefix="/api/v1")
router.include_router(auth.router, prefix="/auth")
router.include_router(school.router, prefix="/school")
