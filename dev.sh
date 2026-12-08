#!/usr/bin/env bash
# Roda a app com Python nativo (uv). Docker só para Postgres/Redis.
# Uso: ./dev.sh up | down | logs [nome] | check
set -euo pipefail
cd "$(dirname "$0")"

export POSTGRES_DB="${POSTGRES_DB:-tasks}"
export POSTGRES_USER="${POSTGRES_USER:-postgres}"
export POSTGRES_PASSWORD="${POSTGRES_PASSWORD:-postgres}"
export POSTGRES_HOST="${POSTGRES_HOST:-localhost}"
export POSTGRES_PORT="${POSTGRES_PORT:-5433}"
export DATABASE_URL="${DATABASE_URL:-postgresql://$POSTGRES_USER:$POSTGRES_PASSWORD@$POSTGRES_HOST:$POSTGRES_PORT/$POSTGRES_DB}"
export REDIS_URL="${REDIS_URL:-redis://localhost:6379/0}"
export DJANGO_DEBUG="${DJANGO_DEBUG:-1}"
export DJANGO_ALLOWED_HOSTS="${DJANGO_ALLOWED_HOSTS:-*}"
export DJANGO_SUPERUSER_USERNAME="${DJANGO_SUPERUSER_USERNAME:-admin}"
export DJANGO_SUPERUSER_EMAIL="${DJANGO_SUPERUSER_EMAIL:-admin@example.com}"
export DJANGO_SUPERUSER_PASSWORD="${DJANGO_SUPERUSER_PASSWORD:-admin}"

PY=.venv/bin/python
RUN_DIR=.run
PORT="${PORT:-8080}"

procs() {
  echo "web|$PY manage.py runserver 0.0.0.0:$PORT"
  echo "worker_huey|$PY manage.py run_huey"
  echo "worker_dramatiq|$PY manage.py rundramatiq -p 1 -t 2"
  echo "worker_q2|$PY manage.py qcluster"
  echo "worker_tasks_db|$PY manage.py db_worker --no-reload"
  echo "worker_chancy|env PYTHONPATH=. .venv/bin/chancy --app chancy_instance.chancy worker start"
  echo "worker_procrastinate|$PY manage.py procrastinate worker"
  echo "worker_flexiq|$PY manage.py flexiq_worker"
  echo "worker_rq|$PY manage.py rqworker default"
}

up() {
  docker compose up -d --wait db redis
  ./entrypoint.sh true  # migrate + superuser + chancy migrate + schema dramatiq-pg
  mkdir -p "$RUN_DIR"
  procs | while IFS='|' read -r name cmd; do
    setsid nohup bash -c "exec $cmd" >"$RUN_DIR/$name.log" 2>&1 &
    echo $! >"$RUN_DIR/$name.pid"
  done
  echo "App:   http://localhost:$PORT/  (admin: admin/admin)"
  echo "Logs:  ./dev.sh logs [nome]   Parar: ./dev.sh down"
}

down() {
  for pidfile in "$RUN_DIR"/*.pid; do
    [ -e "$pidfile" ] || continue
    kill -- "-$(cat "$pidfile")" 2>/dev/null || true
  done
  rm -rf "$RUN_DIR"
  docker compose stop db redis
}

case "${1:-up}" in
  up) up ;;
  down) down ;;
  logs) tail -n 50 -f "$RUN_DIR/${2:-web}.log" ;;
  check) uv run ty check ;;
  *) echo "uso: ./dev.sh up|down|logs [nome]|check" >&2; exit 1 ;;
esac
