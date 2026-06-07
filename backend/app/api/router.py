from fastapi import APIRouter

from .projects import router as projects_router
from .workflow import router as workflow_router
from .stories import router as stories_router
from .storyboards import router as storyboards_router
from .reviews import router as reviews_router

api_router = APIRouter()

api_router.include_router(projects_router)
api_router.include_router(workflow_router)
api_router.include_router(stories_router)
api_router.include_router(storyboards_router)
api_router.include_router(reviews_router)
