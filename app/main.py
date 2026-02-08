from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.redis import get_redis_client, close_redis_client
from app.api import auth, notifications, preferences
from app.websockets import endpoints as ws_endpoints


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for startup and shutdown."""
    # Startup
    print("Starting up...")
    await get_redis_client()
    yield
    # Shutdown
    print("Shutting down...")
    await close_redis_client()


app = FastAPI(
    title=settings.APP_NAME,
    description="Real-time Multi-Channel Notification System",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(notifications.router)
app.include_router(preferences.router)
app.include_router(ws_endpoints.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to NotifyHub API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
