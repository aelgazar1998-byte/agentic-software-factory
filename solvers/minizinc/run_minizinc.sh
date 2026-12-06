#!/usr/bin/env bash
# Solve the declarative budget model if MiniZinc is installed; skip otherwise.
# Refreshes budget.dzn from examples/budget.json first so the data cannot drift.
set -euo pipefail
cd "$(dirname "$0")"
if ! command -v minizinc >/dev/null 2>&1; then
    echo "SKIP minizinc not installed"
    exit 0
fi
PY=../../.venv/bin/python
[ -x "$PY" ] || PY=python3
"$PY" refresh_dzn.py
minizinc --solver Gecode budget.mzn budget.dzn
