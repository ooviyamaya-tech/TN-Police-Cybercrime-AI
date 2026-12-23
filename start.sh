#!/usr/bin/env bash
# One-command local launcher for TN Police Hackathon 2026 prototype.
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"

if [ ! -d "$ROOT/backend/.venv" ]; then
  python3 -m venv "$ROOT/backend/.venv"
fi
"$ROOT/backend/.venv/bin/pip" install -q -r "$ROOT/backend/requirements.txt"

if [ ! -d "$ROOT/frontend/node_modules" ]; then
  npm --prefix "$ROOT/frontend" install --no-audit --no-fund
fi

echo "Starting FastAPI backend on http://127.0.0.1:8000 ..."
"$ROOT/backend/.venv/bin/uvicorn" app.main:app --reload --host 127.0.0.1 --port 8000 \
  --app-dir "$ROOT/backend" &
BACK_PID=$!

echo "Starting React + Vite frontend on http://localhost:5175 ..."
npm --prefix "$ROOT/frontend" run dev &
FRONT_PID=$!

trap 'kill $BACK_PID $FRONT_PID 2>/dev/null || true' EXIT INT TERM
sleep 3
if command -v open >/dev/null 2>&1; then
  open -a "Google Chrome" http://localhost:5175 || true
elif command -v google-chrome >/dev/null 2>&1; then
  google-chrome http://localhost:5175 >/dev/null 2>&1 &
fi
wait
