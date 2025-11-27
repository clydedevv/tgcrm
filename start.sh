#!/bin/bash
set -e

# Run migrations
echo "Running migrations..."
alembic upgrade head

# Start API in background
echo "Starting API..."
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 &

# Start Bot in foreground
echo "Starting Telegram Bot..."
python -m app.telegram.bot

