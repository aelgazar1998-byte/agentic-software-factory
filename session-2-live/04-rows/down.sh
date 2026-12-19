#!/usr/bin/env bash
# down.sh -- remove the s2live container and nothing else.
# Run it from this folder: bash down.sh   (safe to run twice)
set -eu

if ! command -v docker >/dev/null 2>&1; then
  echo "docker: not found. install Docker Desktop, then run this again."
  exit 2
fi

if [ -n "$(docker ps -aq --filter name=^s2live$)" ]; then
  docker rm -f s2live >/dev/null
  echo "removed container s2live"
else
  echo "container s2live already gone"
fi
