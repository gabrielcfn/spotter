import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.auth import router as auth_router
from app.database import initialize_database

FRONTEND_DIR = Path(
    os.environ.get(
        "SPOTTER_FRONTEND_DIR",
        Path(__file__).resolve().parents[2] / "frontend" / "out",
    )
)
DATABASE_PATH = Path(
    os.environ.get(
        "SPOTTER_DATABASE_PATH",
        Path(__file__).resolve().parents[1] / "data" / "spotter.sqlite3",
    )
)


def create_app(
    frontend_dir: Path = FRONTEND_DIR, database_path: Path = DATABASE_PATH
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        initialize_database(database_path)
        yield

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    api = FastAPI(title="Spotter", redoc_url=None)
    api.state.database_path = database_path
    api.include_router(auth_router)

    @api.middleware("http")
    async def no_cache(request: Request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    @api.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api", include_in_schema=False)
    def api_root() -> RedirectResponse:
        return RedirectResponse("/api/")

    # Montar a API primeiro impede que o 404 HTML do Next.js capture /api/*.
    app.mount("/api", api)
    app.mount(
        "/",
        StaticFiles(directory=frontend_dir, html=True, check_dir=False),
        name="frontend",
    )
    return app


app = create_app()
