#!/usr/bin/env bash
# setup.sh - create a local .venv and install z3-solver for this lab.
# run: ./setup.sh   (safe to run twice; needs python3 and internet once)
set -eu
cd "$(dirname "$0")"
if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found - install Python 3 (python.org) and rerun ./setup.sh"
  exit 2
fi
[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/python -m pip install --quiet z3-solver
echo "ready: .venv has z3-solver"
