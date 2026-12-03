from fastapi import APIRouter
from .auth import router as auth_router
from .user import router as user_router
from .files import router as files_router
from .lab import router as lab_router
from .equipment import router as equipment_router
from .reservation import router as reservation_router
from .ai import router as ai_router

# 总路由，统一前缀 /api
api_router = APIRouter(prefix="/api")
api_router.include_router(auth_router)
api_router.include_router(user_router)
api_router.include_router(files_router)
api_router.include_router(lab_router)
api_router.include_router(equipment_router)
api_router.include_router(reservation_router)
api_router.include_router(ai_router)
