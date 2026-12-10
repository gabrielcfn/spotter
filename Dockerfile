FROM node:26.15.0-slim AS frontend
ENV NEXT_TELEMETRY_DISABLED=1
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM ghcr.io/astral-sh/uv:0.13.14 AS uv
FROM python:3.14-slim

COPY --from=uv /uv /usr/local/bin/uv

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_PYTHON_DOWNLOADS=never \
    SPOTTER_FRONTEND_DIR=/app/frontend \
    SPOTTER_DATABASE_PATH=/data/spotter.sqlite3 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

RUN groupadd --system spotter \
    && useradd --system --gid spotter spotter \
    && mkdir /data \
    && chown spotter:spotter /data

COPY backend/app ./app
COPY --from=frontend /frontend/out ./frontend
USER spotter

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
