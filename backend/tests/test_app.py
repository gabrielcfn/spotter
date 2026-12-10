import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as client:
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
    assert 'src="/assets/health.js"' in response.text
    assert 'href="/assets/style.css"' in response.text
    assert 'role="status"' in response.text


@pytest.mark.parametrize(
    ("path", "content_type", "content"),
    [
        ("/assets/style.css", "text/css", "#0e7c7b"),
        ("/assets/health.js", "text/javascript", 'fetch("/api/health"'),
    ],
)
def test_assets(client, path, content_type, content):
    response = client.get(path)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith(content_type)
    assert content in response.text


@pytest.mark.parametrize(
    "path",
    ["/api/missing", "/api", "/assets/missing.js", "/missing"],
)
def test_unknown_routes_do_not_return_home(client, path):
    response = client.get(path)

    assert response.status_code == 404
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"detail": "Not Found"}


def test_api_rejects_wrong_method(client):
    assert client.post("/api/health").status_code == 405


def test_openapi_contains_only_api_endpoints(client):
    response = client.get("/api/openapi.json")

    assert response.status_code == 200
    assert set(response.json()["paths"]) == {"/api/health"}
