#!/usr/bin/env bash
# Start Dahab AI (database + backend + frontend) with Docker.
#   ./launch.sh           start everything (Ctrl+C stops it)
#   ./launch.sh --seed    also reset and seed the demo account and debts
#   ./launch.sh --down    stop and remove the containers (data is kept)
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

SEED=0
for arg in "$@"; do
  case "$arg" in
    --seed) SEED=1 ;;
    --down) docker compose down; exit 0 ;;
    -h|--help) sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; exit 1 ;;
  esac
done

command -v docker >/dev/null || { echo "Docker is not installed." >&2; exit 1; }
docker compose version >/dev/null 2>&1 || { echo "Docker Compose v2 is required." >&2; exit 1; }

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example. Set LLM_API_KEY and LLM_MODEL in it to enable the AI advisor."
fi
if [ ! -f frontend/.env ] && [ -f frontend/.env.example ]; then
  cp frontend/.env.example frontend/.env
fi

# The container's database port is only for tools on this machine; move it if 5432 is taken.
if [ -z "${DB_PORT:-}" ] && ss -ltn 2>/dev/null | grep -qE '[:.]5432\s'; then
  export DB_PORT=5433
  while ss -ltn 2>/dev/null | grep -qE "[:.]${DB_PORT}\s"; do DB_PORT=$((DB_PORT + 1)); done
  echo "Port 5432 is in use, publishing the database on $DB_PORT instead."
fi

if [ "$SEED" = 1 ]; then
  docker compose up -d --build db backend
  echo "Waiting for the backend..."
  until docker compose exec -T backend python -c "import app.main" >/dev/null 2>&1; do sleep 2; done
  docker compose exec -T backend python -m app.seed.run_seed
fi

cat <<MSG

  App:     http://localhost:5173
  API:     http://localhost:8000/docs
  Demo:    demo@debtsolver.dev / demo1234 (run with --seed to create it)

MSG
exec docker compose up --build
