import json
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import database
from app.auth import token_hash
from app.database import connect, initialize_database
from app.main import create_app


def legacy_database(path):
    with connect(path) as db:
        db.execute(
            "CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "username TEXT NOT NULL UNIQUE CHECK(length(trim(username)) > 0), "
            "created_at TEXT NOT NULL) STRICT"
        )
        db.execute(
            "CREATE TABLE sessions (id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE, "
            "token_hash TEXT NOT NULL UNIQUE, expires_at TEXT NOT NULL) STRICT"
        )
        db.execute("CREATE INDEX sessions_expiry ON sessions(expires_at)")
        db.execute("CREATE INDEX sessions_user ON sessions(user_id)")
        db.execute("PRAGMA user_version = 1")
        db.execute(
            "INSERT INTO users(id, username, created_at) "
            "VALUES (42, 'user', '2026-12-10')"
        )
        db.execute(
            "INSERT INTO sessions(user_id, token_hash, expires_at) VALUES (42, ?, ?)",
            (token_hash("legacy-token"), "2100-01-01T00:00:00+00:00"),
        )


def test_v1_migration_preserves_ids_sessions_and_creates_consistent_backup(tmp_path):
    path = tmp_path / "spotter.sqlite3"
    legacy_database(path)
    initialize_database(path)
    backups = list(tmp_path.glob("spotter.v1-*.sqlite3"))
    assert len(backups) == 1
    with connect(backups[0]) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 1
        assert db.execute("SELECT id FROM users").fetchone()[0] == 42
        stored_hash = db.execute("SELECT token_hash FROM sessions").fetchone()[0]
        assert stored_hash == token_hash("legacy-token")
    with TestClient(create_app(database_path=path)) as client:
        assert client.get(
            "/api/session", headers={"Cookie": "spotter_session=legacy-token"}
        ).json() == {"id": 42, "username": "user"}
    initialize_database(path)
    assert len(list(tmp_path.glob("spotter.v1-*.sqlite3"))) == 1
    with connect(path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 2
        assert db.execute("SELECT user_id FROM programs").fetchone()[0] == 42
        assert db.execute("SELECT count(*) FROM workouts").fetchone()[0] == 4
        assert db.execute("PRAGMA foreign_key_check").fetchall() == []


def test_migration_failure_rolls_back_ddl_and_preserves_legacy_data(
    tmp_path, monkeypatch
):
    path = tmp_path / "spotter.sqlite3"
    legacy_database(path)
    with monkeypatch.context() as patch:
        patch.setattr(
            database, "DOMAIN_SCHEMA", database.DOMAIN_SCHEMA + ("INVALID SQL",)
        )
        with pytest.raises(sqlite3.OperationalError):
            initialize_database(path)
    with connect(path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 1
        assert (
            db.execute(
                "SELECT count(*) FROM sqlite_master WHERE name = 'programs'"
            ).fetchone()[0]
            == 0
        )
        assert db.execute("SELECT user_id FROM sessions").fetchone()[0] == 42
    initialize_database(path)
    with connect(path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 2


def test_implemented_schema_matches_approved_tables_columns_keys_and_uniqueness(
    tmp_path,
):
    path = tmp_path / "spotter.sqlite3"
    initialize_database(path)
    proposal = json.loads(
        (Path(__file__).resolve().parents[2] / "docs" / "schema.json").read_text()
    )["tables"]
    with connect(path) as db:
        actual = {
            row["name"]
            for row in db.execute("PRAGMA table_list")
            if not row["name"].startswith("sqlite_")
        }
        assert actual == set(proposal)
        for table, spec in proposal.items():
            columns = {row["name"] for row in db.execute(f"PRAGMA table_info({table})")}
            assert columns == set(spec["columns"]), table
            assert (
                next(
                    row["strict"]
                    for row in db.execute("PRAGMA table_list")
                    if row["name"] == table
                )
                == 1
            )
            fks = {
                (row["from"], row["table"], row["to"], row["on_delete"])
                for row in db.execute(f"PRAGMA foreign_key_list({table})")
            }
            assert fks == {
                (fk["columns"][0], fk["table"], fk["references"][0], fk["on_delete"])
                for fk in spec.get("foreign_keys", [])
            }
            unique_indexes = {
                tuple(
                    info["name"]
                    for info in db.execute(f"PRAGMA index_info({index['name']})")
                )
                for index in db.execute(f"PRAGMA index_list({table})")
                if index["unique"] and not index["partial"]
            }
            assert set(map(tuple, spec.get("unique", []))) <= unique_indexes
        assert (
            db.execute(
                "SELECT count(*) FROM sqlite_master "
                "WHERE name = 'programs_active' AND sql LIKE '%WHERE is_active = 1'"
            ).fetchone()[0]
            == 1
        )
