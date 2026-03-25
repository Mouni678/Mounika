# Stage 1: build Next.js static export
FROM node:22-slim AS frontend-build
WORKDIR /frontend
COPY frontend/package*.json frontend/package-lock.json ./
RUN npm ci
COPY frontend .
RUN npm run build

# Stage 2: FastAPI backend + static files
FROM python:3.12-slim
WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

COPY backend/pyproject.toml ./
RUN uv pip install --system \
    "fastapi>=0.115.0" \
    "uvicorn[standard]>=0.32.0" \
    "python-jose[cryptography]>=3.3.0" \
    "openai>=1.54.0" \
    "python-multipart>=0.0.12"

COPY --from=frontend-build /frontend/out ./static
COPY backend/app ./app
COPY backend/run.py ./

RUN mkdir -p /app/data

EXPOSE 8000
CMD ["python", "run.py"]
