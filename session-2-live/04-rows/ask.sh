#!/usr/bin/env bash
# ask.sh -- run the SAME select on notes as one role, so you see row level security work.
# Run it from this folder: bash ask.sh client_a   (roles: client_a, client_b, postgres)
set -eu

role="${1:-}"
case "$role" in
  client_a|client_b|postgres) ;;
  *) echo "usage: bash ask.sh client_a | client_b | postgres"; exit 2 ;;
esac

if ! command -v docker >/dev/null 2>&1; then
  echo "docker: not found. install Docker Desktop, then run this again."
  exit 2
fi
if [ -z "$(docker ps -q --filter name=^s2live$)" ]; then
  echo "container s2live is not up. run: bash up.sh"
  exit 2
fi

echo "role $role runs: SELECT * FROM notes"
docker exec s2live psql -U "$role" -d postgres -P pager=off \
  -c "SELECT id, client, body FROM notes ORDER BY id;"
