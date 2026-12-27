#!/usr/bin/env bash
# doctor.sh -- what this story needs. One line per need, ends with READY or NOT READY.
cd "$(dirname "$0")" || exit 1
STORY="$PWD/00-shop-small-model"
[ -f "$STORY/env.local" ] && { . "$STORY/env.local"; export ASF_VENV; }
ASF_VENV="${ASF_VENV:-$STORY/.venv}"
PY="$ASF_VENV/bin/python3"
ok=1
have() { command -v "$1" >/dev/null 2>&1; }
have python3 && echo "python3 OK" || { echo "python3 MISSING"; ok=0; }
have uv && echo "uv OK -- builds the venv if it is missing" \
  || echo "uv MISSING -- only needed to build the venv"
if [ -x "$PY" ]; then
  echo "venv OK -- found"
  if merr=$("$PY" -c "import mlx_lm" 2>&1); then echo "mlx-lm OK -- the small-model tools"
  elif printf '%s' "$merr" | grep -qi metal; then
    echo "mlx-lm installed, but no GPU can be reached from here"; ok=0
  else echo "mlx-lm MISSING -- run: uv pip install --python \"$PY\" mlx-lm"; ok=0; fi
else
  echo "venv MISSING at $ASF_VENV -- run: bash 0-start.sh"
  ok=0
fi
if ls "$HOME/.cache/huggingface/hub" 2>/dev/null | grep -q "Qwen2.5-1.5B-Instruct-4bit"; then
  echo "model OK -- in the local cache of this machine"
else
  echo "model MISSING from the local cache"
  ok=0
fi
free=$(df -g "$(dirname "$ASF_VENV")" 2>/dev/null | awk 'NR==2{print $4}')
if [ "${free:-0}" -ge 5 ]; then echo "disk OK -- ${free:-?} GB free where the venv lives"
else echo "disk LOW -- ${free:-?} GB free where the venv lives; this check wants 5"; ok=0; fi
if [ "$ok" = 1 ]; then echo "READY"; else echo "NOT READY -- see the lines above"; fi
exit 0
