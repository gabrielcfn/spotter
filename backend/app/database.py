import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


@contextmanager
def connect(path: Path) -> Iterator[sqlite3.Connection]:
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def initialize_database(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1):
            raise RuntimeError("Versão do banco incompatível; migração necessária.")
        if version == 0:
            tables = db.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
            if tables:
                raise RuntimeError("Banco sem versão reconhecida; migração necessária.")
            db.execute(
                """CREATE TABLE users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE CHECK(length(trim(username)) > 0),
                    created_at TEXT NOT NULL
                ) STRICT"""
            )
            db.execute(
                """CREATE TABLE sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    token_hash TEXT NOT NULL UNIQUE,
                    expires_at TEXT NOT NULL
                ) STRICT"""
            )
            db.execute("CREATE INDEX sessions_expiry ON sessions(expires_at)")
            db.execute("CREATE INDEX sessions_user ON sessions(user_id)")
            db.execute("PRAGMA user_version = 1")
        db.execute(
            "INSERT INTO users(username, created_at) VALUES (?, ?) "
            "ON CONFLICT(username) DO NOTHING",
            ("user", utc_now()),
        )
