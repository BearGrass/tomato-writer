from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import (
    projects_router,
    characters_router,
    chapters_router,
    scenes_router,
    foreshadowings_router,
    ai_router
)
from .database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Tomato Writer API",
    description="番茄短篇写作助手 API",
    version="0.1.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(projects_router, prefix="/api/projects", tags=["projects"])
app.include_router(characters_router, prefix="/api/characters", tags=["characters"])
app.include_router(chapters_router, prefix="/api/chapters", tags=["chapters"])
app.include_router(scenes_router, prefix="/api/scenes", tags=["scenes"])
app.include_router(foreshadowings_router, prefix="/api/foreshadowings", tags=["foreshadowings"])
app.include_router(ai_router, prefix="/api/ai", tags=["ai"])


@app.get("/")
async def root():
    return {"message": "Welcome to Tomato Writer API"}


@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}