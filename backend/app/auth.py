import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field

from app.database import connect, utc_now

COOKIE_NAME = "spotter_session"
SESSION_SECONDS = 24 * 60 * 60

router = APIRouter(tags=["session"])


class Credentials(BaseModel):
    username: Annotated[str, Field(min_length=1, max_length=64)]
    password: Annotated[str, Field(min_length=1, max_length=256)]


class User(BaseModel):
    id: int
    username: str


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def require_same_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    expected = f"{request.url.scheme}://{request.url.netloc}"
    if (origin is not None and origin != expected) or request.headers.get(
        "sec-fetch-site"
    ) == "cross-site":
        raise HTTPException(status_code=403, detail="Origem não permitida.")


def current_user(request: Request) -> User:
    token = request.cookies.get(COOKIE_NAME)
    if token:
        with connect(request.app.state.database_path) as db:
            row = db.execute(
                "SELECT users.id, users.username FROM sessions "
                "JOIN users ON users.id = sessions.user_id "
                "WHERE token_hash = ? AND expires_at > ?",
                (token_hash(token), utc_now()),
            ).fetchone()
        if row:
            return User(id=row["id"], username=row["username"])
    raise HTTPException(status_code=401, detail="Sessão inválida ou expirada.")


@router.post("/login", dependencies=[Depends(require_same_origin)])
def login(credentials: Credentials, request: Request, response: Response) -> User:
    if not (
        secrets.compare_digest(credentials.username.encode(), b"user")
        and secrets.compare_digest(credentials.password.encode(), b"password")
    ):
        raise HTTPException(status_code=401, detail="Usuário ou senha inválidos.")

    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(UTC) + timedelta(seconds=SESSION_SECONDS)
    with connect(request.app.state.database_path) as db:
        row = db.execute(
            "SELECT id, username FROM users WHERE username = ?", ("user",)
        ).fetchone()
        previous = request.cookies.get(COOKIE_NAME)
        if previous:
            db.execute(
                "DELETE FROM sessions WHERE token_hash = ?", (token_hash(previous),)
            )
        db.execute("DELETE FROM sessions WHERE expires_at <= ?", (utc_now(),))
        db.execute(
            "INSERT INTO sessions(user_id, token_hash, expires_at) VALUES (?, ?, ?)",
            (row["id"], token_hash(token), expires_at.isoformat(timespec="seconds")),
        )
    response.set_cookie(
        COOKIE_NAME,
        token,
        max_age=SESSION_SECONDS,
        expires=expires_at,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
        path="/",
    )
    return User(id=row["id"], username=row["username"])


@router.get("/session")
def session(user: Annotated[User, Depends(current_user)]) -> User:
    return user


@router.post("/logout", dependencies=[Depends(require_same_origin)])
def logout(request: Request, response: Response) -> dict[str, str]:
    token = request.cookies.get(COOKIE_NAME)
    if token:
        with connect(request.app.state.database_path) as db:
            db.execute(
                "DELETE FROM sessions WHERE token_hash = ?", (token_hash(token),)
            )
    response.delete_cookie(
        COOKIE_NAME,
        path="/",
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="lax",
    )
    return {"status": "ok"}
