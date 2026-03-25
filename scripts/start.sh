#!/bin/bash
set -e

cd "$(dirname "$0")/.."

docker build -t kanban-studio .
docker run -d \
  --name kanban-studio \
  -p 8000:8000 \
  -e OPENROUTER_API_KEY="${OPENROUTER_API_KEY:-}" \
  -e DB_PATH=/app/data/kanban.db \
  -v "$(pwd)/data:/app/data" \
  kanban-studio

echo "Kanban Studio running at http://localhost:8000"
