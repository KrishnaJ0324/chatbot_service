#!/usr/bin/env bash
# Brewline Chatbot — one-command quickstart (macOS / Linux)
# Usage:  ./quickstart.sh

set -euo pipefail

echo
echo "Chatbot Service - Quickstart"
echo "============================="

ENV_PATH="backend/.env"
if [ ! -f "$ENV_PATH" ]; then
  echo "No $ENV_PATH found. Let's create one."
  read -r -p "Paste your Anthropic API key (starts with sk-ant-): " KEY
  if [ -z "${KEY:-}" ]; then
    echo "API key is required. Aborting." >&2
    exit 1
  fi
  cat > "$ENV_PATH" <<EOF
DATABASE_URL=postgresql+psycopg://chatbot:chatbot@localhost:5433/chatbot
ANTHROPIC_API_KEY=$KEY
ANTHROPIC_MODEL=claude-haiku-4-5-20251001
MAX_DOC_CHARS=50000
HISTORY_TURNS=20
EOF
  echo "Wrote $ENV_PATH"
else
  echo "Using existing $ENV_PATH"
fi

echo
echo "Starting Postgres + backend..."
docker compose up --build -d

echo
echo "Up and running."
echo
echo "  Admin (upload docs):  http://localhost:8000/admin"
echo "  Health check:         http://localhost:8000/health"
echo
echo "Stop with:  docker compose down"
