#!/usr/bin/env bash
# Create the virtualenv and install pinned dependencies.
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
    python3 -m venv .venv
fi
./.venv/bin/pip install --quiet --upgrade pip
./.venv/bin/pip install --quiet -r requirements.txt
./.venv/bin/python -c "import z3, ortools, pysat, PIL, numpy, skimage, pytest; print('deps ok')"
