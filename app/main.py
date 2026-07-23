from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.api.complaints import router as complaints_router
from app.api.copilot import router as copilot_router

# Import models so they are registered with SQLAlchemy metadata

import app.models  # noqa: F401


# app = FastAPI()

# @app.get("/")
# async def root():
#     return {"message": "AIVOA backend is running"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    await init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(complaints_router, prefix="/api")
app.include_router(copilot_router, prefix="/api")

# Health check
@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "app": settings.APP_NAME}