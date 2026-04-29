from fastapi import APIRouter

from app.api.routes import auth, dashboard, github, projects, tasks, users

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(projects.router, prefix="/projects", tags=["Projects"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(github.router, prefix="/github", tags=["GitHub"])
api_router.include_router(dashboard.router, tags=["Dashboard"])

__all__ = ["api_router"]
