import os
from pathlib import Path

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from api.routes import debts, demo, goals, profiles, transactions
from api.services.errors import DatabaseOperationError, ResourceNotFoundError
from api.services.supabase_client import SupabaseConfigError, is_supabase_configured

LOCAL_DEMO_ORIGINS = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
]
BASE_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = BASE_DIR / "frontend"


def get_allowed_origins() -> list[str]:
    configured_origins = os.getenv("API_ALLOWED_ORIGINS", "").strip()
    if not configured_origins:
        return LOCAL_DEMO_ORIGINS

    return [
        origin.strip()
        for origin in configured_origins.split(",")
        if origin.strip()
    ]

app = FastAPI(
    title="EspantaDivida API",
    description="API inicial do projeto demonstrativo EspantaDivida.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(profiles.router)
app.include_router(transactions.router)
app.include_router(debts.router)
app.include_router(goals.router)
app.include_router(demo.router)
app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")


@app.exception_handler(ResourceNotFoundError)
async def resource_not_found_handler(
    request: Request,
    exc: ResourceNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": "Resource not found."},
    )


@app.exception_handler(DatabaseOperationError)
async def database_operation_error_handler(
    request: Request,
    exc: DatabaseOperationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Database operation failed."},
    )


@app.exception_handler(SupabaseConfigError)
async def supabase_config_error_handler(
    request: Request,
    exc: SupabaseConfigError,
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": "Database is not configured."},
    )


@app.get("/")
def read_root() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/app")
def read_app() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "app.html")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/database")
def database_health_check() -> dict[str, bool]:
    return {"configured": is_supabase_configured()}
