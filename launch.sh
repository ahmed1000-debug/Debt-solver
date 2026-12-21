#!/usr/bin/env bash
# ./launch.sh          start the app in the background
# ./launch.sh --seed   start it and create the demo account
# ./launch.sh --down   stop it
cd "$(dirname "$0")" || exit 1

[ "$1" = "--down" ] && exec docker compose down
[ -f .env ] || { cp .env.example .env; echo "Created .env - add LLM_API_KEY and LLM_MODEL to it."; }

docker compose up -d --build --wait backend frontend || exit 1
[ "$1" = "--seed" ] && docker compose exec -T backend python -m app.seed.run_seed

echo
echo "App:  http://localhost:5173"
echo "API:  http://localhost:8000/docs"
echo "Logs: docker compose logs -f"
