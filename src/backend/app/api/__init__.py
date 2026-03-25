"""
API 路由

所有 API 路由的聚合
"""
from fastapi import APIRouter

from .auth import router as auth_router
from .children import router as children_router
from .templates import router as templates_router
from .tasks import router as tasks_router
from .statistics import router as statistics_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["认证"])
api_router.include_router(children_router, prefix="/children", tags=["孩子管理"])
api_router.include_router(templates_router, prefix="/templates", tags=["模板管理"])
api_router.include_router(tasks_router, prefix="/tasks", tags=["任务管理"])
api_router.include_router(statistics_router, prefix="/statistics", tags=["统计"])
