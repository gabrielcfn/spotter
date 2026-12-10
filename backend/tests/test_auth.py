import sqlite3
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.auth import COOKIE_NAME, SESSION_SECONDS, token_hash
from app.database import connect, initialize_database, utc_now
from app.main import create_app


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "spotter.sqlite3"


@pytest.fixture
def client(db_path):
    with TestClient(create_app(database_path=db_path)) as client:
        yield client


def login(client):
    return client.post("/api/login", json={"username": "user", "password": "password"})


def test_private_session_requires_authentication(client):
    response = client.get("/api/session")
    assert response.status_code == 401
    assert response.headers["cache-control"] == "no-store"
    assert client.get("/api/health").status_code == 200


@pytest.mark.parametrize(
    ("username", "password"),
    [
        ("user", "wrong"),
        ("other", "password"),
        ("usuário", "senha"),
        ("USER", "password"),
    ],
)
def test_invalid_credentials(client, db_path, username, password):
    response = client.post(
        "/api/login", json={"username": username, "password": password}
    )
    assert response.status_code == 401
    assert COOKIE_NAME not in response.cookies
    with connect(db_path) as db:
        assert db.execute("SELECT count(*) FROM sessions").fetchone()[0] == 0


def test_login_cookie_and_hashed_token(client, db_path):
    response = login(client)
    assert response.status_code == 200
    assert response.json() == {"id": 1, "username": "user"}
    assert response.headers["cache-control"] == "no-store"
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert "path=/" in cookie
    assert f"max-age={SESSION_SECONDS}" in cookie
    assert "secure" not in cookie
    token = client.cookies[COOKIE_NAME]
    with connect(db_path) as db:
        row = db.execute("SELECT * FROM sessions").fetchone()
        assert row["token_hash"] == token_hash(token)
        assert token not in dict(row).values()
        expires = datetime.fromisoformat(row["expires_at"])
        assert 86395 <= (expires - datetime.now(UTC)).total_seconds() <= 86400
        assert "password" not in {
            column["name"] for column in db.execute("PRAGMA table_info(users)")
        }
    assert client.get("/api/session").json() == {"id": 1, "username": "user"}


def test_secure_cookie_on_https(db_path):
    with TestClient(
        create_app(database_path=db_path), base_url="https://testserver"
    ) as c:
        response = login(c)
        assert "; secure" in response.headers["set-cookie"].lower()
        assert c.get("/api/session").status_code == 200


def test_session_survives_app_restart_and_seed_is_idempotent(client, db_path):
    login(client)
    token = client.cookies[COOKIE_NAME]
    with TestClient(create_app(database_path=db_path)) as restarted:
        response = restarted.get(
            "/api/session", headers={"Cookie": f"{COOKIE_NAME}={token}"}
        )
        assert response.json() == {"id": 1, "username": "user"}
    with connect(db_path) as db:
        assert db.execute("SELECT count(*) FROM users").fetchone()[0] == 1
        assert db.execute("SELECT count(*) FROM sessions").fetchone()[0] == 1
        tables = {
            row[0]
            for row in db.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        }
        assert len(tables) == 10
        assert {"users", "sessions", "programs", "scheduled_workouts"} <= tables


def test_logout_revokes_token_on_server_and_clears_cookie(client):
    login(client)
    token = client.cookies[COOKIE_NAME]
    response = client.post("/api/logout")
    assert response.status_code == 200
    assert "max-age=0" in response.headers["set-cookie"].lower()
    assert client.get("/api/session").status_code == 401
    assert (
        client.get(
            "/api/session", headers={"Cookie": f"{COOKIE_NAME}={token}"}
        ).status_code
        == 401
    )
    assert client.post("/api/logout").status_code == 200


def test_expiration_and_cleanup(client, db_path):
    login(client)
    with connect(db_path) as db:
        db.execute("UPDATE sessions SET expires_at = '2000-01-01T00:00:00+00:00'")
    assert client.get("/api/session").status_code == 401
    assert login(client).status_code == 200
    with connect(db_path) as db:
        assert db.execute("SELECT count(*) FROM sessions").fetchone()[0] == 1


def test_token_tampering_and_rotation(client):
    login(client)
    first = client.cookies[COOKIE_NAME]
    assert (
        client.get(
            "/api/session", headers={"Cookie": f"{COOKIE_NAME}={first}tampered"}
        ).status_code
        == 401
    )
    assert login(client).status_code == 200
    assert client.cookies[COOKIE_NAME] != first
    assert (
        client.get(
            "/api/session", headers={"Cookie": f"{COOKIE_NAME}={first}"}
        ).status_code
        == 401
    )


@pytest.mark.parametrize("path", ["/api/login", "/api/logout"])
@pytest.mark.parametrize(
    "headers",
    [
        {"Origin": "https://other.example"},
        {"Sec-Fetch-Site": "cross-site"},
        {"Origin": "null"},
    ],
)
def test_cross_origin_mutations_are_rejected(client, path, headers):
    response = client.post(
        path, headers=headers, json={"username": "user", "password": "password"}
    )
    assert response.status_code == 403


def test_same_origin_login_and_logout(client):
    assert (
        client.post(
            "/api/login",
            headers={"Origin": "http://testserver"},
            json={"username": "user", "password": "password"},
        ).status_code
        == 200
    )
    assert (
        client.post("/api/logout", headers={"Origin": "http://testserver"}).status_code
        == 200
    )


def test_session_returns_only_its_user(client, db_path):
    with connect(db_path) as db:
        db.execute(
            "INSERT INTO users(username, created_at) VALUES (?, ?)",
            ("other", utc_now()),
        )
        db.execute(
            "INSERT INTO sessions(user_id, token_hash, expires_at) VALUES (?, ?, ?)",
            (
                2,
                token_hash("other-token"),
                (datetime.now(UTC) + timedelta(hours=1)).isoformat(timespec="seconds"),
            ),
        )
    login(client)
    assert client.get("/api/session").json() == {"id": 1, "username": "user"}
    assert client.get(
        "/api/session", headers={"Cookie": f"{COOKIE_NAME}=other-token"}
    ).json() == {"id": 2, "username": "other"}
    assert (
        client.post(
            "/api/login", json={"username": "other", "password": "password"}
        ).status_code
        == 401
    )


def test_foreign_keys_are_enabled(client, db_path):
    with pytest.raises(sqlite3.IntegrityError), connect(db_path) as db:
        db.execute(
            "INSERT INTO sessions(user_id, token_hash, expires_at) VALUES (?, ?, ?)",
            (999, "invalid", utc_now()),
        )


def test_unknown_database_version_is_not_reset(db_path):
    with sqlite3.connect(db_path) as db:
        db.execute("PRAGMA user_version = 99")
    with pytest.raises(RuntimeError, match="migração"):
        initialize_database(db_path)
    with sqlite3.connect(db_path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 99


def test_unversioned_existing_database_is_not_overwritten(db_path):
    with sqlite3.connect(db_path) as db:
        db.execute("CREATE TABLE existing(value TEXT)")
        db.execute("INSERT INTO existing VALUES ('preservar')")
    with pytest.raises(RuntimeError, match="migração"):
        initialize_database(db_path)
    with sqlite3.connect(db_path) as db:
        assert db.execute("SELECT value FROM existing").fetchone()[0] == "preservar"
