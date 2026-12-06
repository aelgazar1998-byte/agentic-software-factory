#!/usr/bin/env bash
# Run every solver example end to end. Uses .venv, creating it if missing.
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
    bash install.sh
fi
PY="./.venv/bin/python"

# Example images/specs are deterministic and shipped with the repo; redraw
# them only when missing, or force with: bash run_all.sh --regen
if [ "${1:-}" = "--regen" ] || [ ! -f examples/reference.png ] \
    || [ ! -f examples/candidate.png ]; then
    echo "== generating example images and specs =="
    $PY examples/make_examples.py
fi

echo "== rule set proofs (Z3) =="
$PY rules_z3.py examples/rules.json

echo "== budget split (OR-Tools LP) =="
$PY budget_ortools.py examples/budget.json

echo "== creative x placement validity (PySAT) =="
$PY placement_pysat.py examples/placements.json

echo "== weekly test schedule (CP-SAT) =="
$PY schedule_cpsat.py examples/schedule.json

echo "== measure reference image =="
$PY visual/measure.py examples/reference.png --layers examples/candidate_layers.json

echo "== layout rules (Z3) =="
$PY visual/layout_z3.py examples/ref_spec.json examples/candidate_layers.json

echo "== candidate vs reference diff =="
$PY visual/compare_ref.py examples/reference.png examples/candidate.png \
    --layers examples/candidate_layers.json --spec examples/ref_spec.json

echo "== declarative budget model (MiniZinc, optional) =="
bash minizinc/run_minizinc.sh

echo "== all examples done =="
