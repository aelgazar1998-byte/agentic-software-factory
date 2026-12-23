#!/usr/bin/env bash
# ask.sh -- send one SQL statement to the lab database as the restricted role agent_ro (select-only).
# Run it from this folder: bash ask.sh 'select count(*) from orders'
set -euo pipefail
NAME=s3live

if [ $# -ne 1 ]; then echo "usage: bash ask.sh '<sql>'"; exit 2; fi
command -v docker >/dev/null 2>&1 || {
  echo "missing tool: docker. Install Docker Desktop, then run this again."
  exit 2
}
docker ps --format '{{.Names}}' | grep -qx "$NAME" || {
  echo "container ${NAME} is not running. Run: bash up.sh"
  exit 2
}

docker exec "$NAME" psql -U agent_ro -d postgres -c "$1"
