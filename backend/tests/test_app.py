import re

import pytest
from fastapi.testclient import TestClient

from app.main import FRONTEND_DIR, create_app


@pytest.fixture
def client(tmp_path):
    (tmp_path / "index.html").write_text(
        '<html lang="pt-BR"><h1>Spotter</h1><script src="/_next/app.js"></script>'
        '<link rel="stylesheet" href="/_next/style.css"></html>'
    )
    (tmp_path / "404.html").write_text("<h1>Página não encontrada</h1>")
    assets = tmp_path / "_next"
    assets.mkdir()
    (assets / "app.js").write_text("console.log('Spotter');")
    (assets / "style.css").write_text("body { color: #0e7c7b; }")
    with TestClient(create_app(tmp_path, tmp_path / "spotter.sqlite3")) as client:
        yield client


def test_health(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"status": "ok"}


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert '<html lang="pt-BR">' in response.text
    assert 'src="/_next/app.js"' in response.text


@pytest.mark.parametrize(
    ("path", "content_type", "content"),
    [
        ("/_next/style.css", "text/css", "#0e7c7b"),
        ("/_next/app.js", "text/javascript", "Spotter"),
    ],
)
def test_assets(client, path, content_type, content):
    response = client.get(path)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith(content_type)
    assert content in response.text


@pytest.mark.parametrize("path", ["/api/missing", "/api", "/api/"])
def test_unknown_api_routes_do_not_return_html(client, path):
    response = client.get(path)

    assert response.status_code == 404
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"detail": "Not Found"}


@pytest.mark.parametrize("path", ["/missing", "/_next/missing.js"])
def test_unknown_static_routes_return_404(client, path):
    response = client.get(path)

    assert response.status_code == 404
    assert "Página não encontrada" in response.text


def test_api_rejects_wrong_method(client):
    assert client.post("/api/health").status_code == 405


def test_openapi_contains_only_api_endpoints(client):
    response = client.get("/api/openapi.json")

    assert response.status_code == 200
    paths = set(response.json()["paths"])
    assert {"/health", "/login", "/session", "/logout", "/program", "/week"} <= paths
    assert "/" not in paths


def test_api_works_without_frontend_build(tmp_path):
    with TestClient(
        create_app(tmp_path / "not-built", tmp_path / "spotter.sqlite3")
    ) as client:
        assert client.get("/api/health").json() == {"status": "ok"}
        assert client.get("/api/missing").status_code == 404


@pytest.mark.skipif(
    not (FRONTEND_DIR / "index.html").exists(),
    reason="Executar npm run build em frontend/ para validar a exportação real",
)
def test_real_frontend_export(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "spotter.sqlite3")) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert "Verificando sua sessão" in response.text
        assert '<html lang="pt-BR">' in response.text
        assets = set(
            re.findall(r'(?:src|href)="(/_next/[^"]+\.(?:js|css))"', response.text)
        )
        assert assets
        for asset in assets:
            assert client.get(asset).status_code == 200, asset
        assert client.get("/missing").status_code == 404
        assert client.get("/api/missing").json() == {"detail": "Not Found"}
