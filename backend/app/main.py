import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

FRONTEND_DIR = Path(
    os.environ.get(
        "SPOTTER_FRONTEND_DIR",
        Path(__file__).resolve().parents[2] / "frontend" / "out",
    )
)


def create_app(frontend_dir: Path = FRONTEND_DIR) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    api = FastAPI(title="Spotter", redoc_url=None)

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
