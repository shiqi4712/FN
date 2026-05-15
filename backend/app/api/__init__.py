from fastapi import APIRouter

from app.api import auth, teachers, objection_types, scripts, ai, dashboard, feedback

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(teachers.router, prefix="/admin/teachers", tags=["老师账号管理"])
api_router.include_router(objection_types.router, prefix="/objection-types", tags=["异议类型"])
api_router.include_router(scripts.router, prefix="/scripts", tags=["话术库"])
api_router.include_router(ai.router, prefix="/ai", tags=["AI服务"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["数据看板"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["反馈"])
