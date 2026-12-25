from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.config import settings
from app.core.logging import setup_logging, logger
from app.models.database import Base, engine
from app.ml.model_manager import model_manager

from app.api.routes.health import router as health_router
from app.api.routes.text import router as text_router
from app.api.routes.image import router as image_router
from app.api.routes.audio import router as audio_router
from app.api.routes.video import router as video_router
from app.api.routes.multimodal import router as multimodal_router
from app.api.routes.history import router as history_router
from app.api.routes.reports import router as reports_router
from app.api.routes.auth import router as auth_router
from app.api.routes.settings import router as settings_router
from app.api.routes.samples import router as samples_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    setup_logging()
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    
    logger.info("Initializing ML Model Manager...")
    model_manager.initialize()
    
    logger.info(f"{settings.APP_NAME} v{settings.APP_VERSION} startup complete.")
    yield
    # Shutdown actions
    logger.info("Shutting down backend services...")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Multimodal Content Forensics & AI Deepfake Detection Engine API",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS configuration
origins = list(set(settings.ALLOWED_ORIGINS + [settings.FRONTEND_URL]))
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Standardized Exception Handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=getattr(status, "HTTP_422_UNPROCESSABLE_CONTENT", 422),
        content={
            "success": False,
            "error": {
                "code": "INVALID_REQUEST",
                "message": "Validation error in request parameters.",
                "details": exc.errors()
            }
        }
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception(f"Unhandled exception on {request.url.path}: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "PROCESSING_ERROR",
                "message": "An internal server error occurred while processing the request."
            }
        }
    )

# Include Routers under /api/v1 and root
api_prefix = settings.API_PREFIX.rstrip("/")

app.include_router(health_router)
app.include_router(health_router, prefix=api_prefix)
app.include_router(text_router, prefix=api_prefix)
app.include_router(image_router, prefix=api_prefix)
app.include_router(audio_router, prefix=api_prefix)
app.include_router(video_router, prefix=api_prefix)
app.include_router(multimodal_router, prefix=api_prefix)
app.include_router(history_router, prefix=api_prefix)
app.include_router(reports_router, prefix=api_prefix)
app.include_router(auth_router, prefix=api_prefix)
app.include_router(settings_router, prefix=api_prefix)
app.include_router(samples_router, prefix=api_prefix)

@app.get("/", summary="Root Endpoint")
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "docs": "/docs",
        "health": f"{api_prefix}/health",
        "api_prefix": api_prefix
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
