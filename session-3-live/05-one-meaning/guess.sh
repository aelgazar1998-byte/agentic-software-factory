#!/usr/bin/env bash
# guess.sh -- measure "revenue" three ad-hoc ways and show the numbers disagree, so one shared definition matters.
# Run it from this folder: bash guess.sh   (needs the lab database: bash up.sh first)
set -euo pipefail
NAME=s3live

command -v docker >/dev/null 2>&1 || {
  echo "missing tool: docker. Install Docker Desktop, then run this again."
  exit 2
}
docker info >/dev/null 2>&1 || {
  echo "docker is not running. Start Docker Desktop, then run this again."
  exit 2
}
docker ps --format '{{.Names}}' | grep -qx "$NAME" || {
  echo "container ${NAME} is not running. Run: bash up.sh"
  exit 2
}

psql() { docker exec "$NAME" psql -U agent_ro -d postgres -t -A -c "$1"; }

echo "Three quick readings people call 'revenue':"
echo "1. all gross:            $(psql "SELECT sum(gross) FROM orders")"
echo "2. gross minus discount: $(psql "SELECT sum(gross - discount) FROM orders")"
echo "3. paid orders only:     $(psql "SELECT sum(gross - discount - refund) FROM orders WHERE status = 'paid'")"
echo "Three guesses, three numbers. One definition fixes this (see metrics.json, then bash three.sh)."
