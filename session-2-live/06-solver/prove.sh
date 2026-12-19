#!/usr/bin/env bash
# prove.sh - run the Z3 gate on the pricing rule in the mode you pass.
# run: ./prove.sh before   (or after; exit 0 proven, 1 counterexample, 2 error)
set -eu
cd "$(dirname "$0")"
mode="${1:-}"
case "$mode" in
  before|after) ;;
  *) echo "usage: ./prove.sh before|after"; exit 2 ;;
esac
[ -x .venv/bin/python ] || { echo "missing .venv - run ./setup.sh first"; exit 2; }
[ -f gate.py ] || { echo "missing file: gate.py"; exit 2; }
exec .venv/bin/python gate.py "$mode"
