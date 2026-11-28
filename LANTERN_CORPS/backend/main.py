"""Main application entry point for the LANTERN CORPS FastAPI backend."""

import sys
from pathlib import Path
from contextlib import asynccontextmanager
from typing import Dict, Any

# Ensure project root is in sys.path so 'backend.*' imports resolve anywhere
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.config import (
    FRONTEND_URL,
    DATA_DIR,
    UPLOAD_DIR,
    BACKEND_HOST,
    BACKEND_PORT
)
from backend.api.health import router as health_router
from backend.api.incidents import router as incidents_router
from backend.api.hotspots import router as hotspots_router
from backend.api.priority import router as priority_router
from backend.api.routing import router as routing_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager ensuring required directories exist upon startup."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title="LANTERN CORPS API",
    description="Geospatial crime analysis, hotspot detection, priority ranking, and routing system",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS middleware
origins = [
    FRONTEND_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000"
]

# De-duplicate while preserving list
unique_origins = list(set([o.rstrip('/') for o in origins if o]))

app.add_middleware(
    CORSMiddleware,
    allow_origins=unique_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers with /api prefix
app.include_router(health_router, prefix="/api")
app.include_router(incidents_router, prefix="/api")
app.include_router(hotspots_router, prefix="/api")
app.include_router(priority_router, prefix="/api")
app.include_router(routing_router, prefix="/api")


# Global Exception Handlers
@app.exception_handler(FileNotFoundError)
async def file_not_found_handler(request: Request, exc: FileNotFoundError):
    """Handle missing file errors gracefully."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc), "error_type": "FileNotFoundError"}
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle value validation and conversion errors."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": str(exc), "error_type": "ValueError"}
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    """Handle uncaught internal exceptions."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": f"Internal server error: {str(exc)}", "error_type": type(exc).__name__}
    )


# Root Endpoint
@app.get("/", tags=["Root"])
def root_endpoint() -> Dict[str, str]:
    """Return welcome message and API version."""
    return {"message": "LANTERN CORPS API", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=BACKEND_HOST, port=BACKEND_PORT, reload=True)
