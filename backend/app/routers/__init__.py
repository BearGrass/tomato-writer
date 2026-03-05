from .projects import router as projects_router
from .characters import router as characters_router
from .chapters import router as chapters_router
from .scenes import router as scenes_router
from .foreshadowings import router as foreshadowings_router
from .ai import router as ai_router

__all__ = [
    "projects_router",
    "characters_router",
    "chapters_router",
    "scenes_router",
    "foreshadowings_router",
    "ai_router"
]