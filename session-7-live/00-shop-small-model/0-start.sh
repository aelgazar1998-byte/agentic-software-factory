#!/bin/bash
# 0-start.sh -- clean start: same data every run, empty results, the adapter stays.
cd "$(dirname "$0")" || exit 1
[ -f env.local ] && { . ./env.local; export ASF_VENV; }
ASF_VENV="${ASF_VENV:-$PWD/.venv}"
PY="$ASF_VENV/bin/python3"
rm -rf out __pycache__
rm -f data/bad.jsonl
mkdir -p out data adapter
if [ ! -x "$PY" ]; then
  echo "venv: missing -- building it with uv (needs internet, about a minute)"
  if command -v uv >/dev/null; then
    uv venv "$ASF_VENV" --python 3.12 >/dev/null 2>&1 && \
      uv pip install --python "$PY" mlx-lm >/dev/null 2>&1
  fi
fi
merr=$("$PY" -c "import mlx_lm" 2>&1 >/dev/null)
if [ -z "$merr" ]; then echo "Small-model tools (mlx-lm): ready"
elif printf '%s' "$merr" | grep -qi metal; then
  echo "Small-model tools (mlx-lm): installed, but no GPU can be reached from here."
else
  echo "Small-model tools (mlx-lm): MISSING -- uv pip install --python \"$PY\" mlx-lm"
fi
if [ -d "$HOME/.cache/huggingface/hub/models--mlx-community--Qwen2.5-1.5B-Instruct-4bit" ]; then
  echo "Model: in the local cache of this machine. Nothing to download."
else
  echo "Model: NOT in the local cache. Ask the teacher before running."
fi
"$PY" make_data.py || echo "Data: could not be written. The story cannot run."
echo "Clean start done. Same data as every run. Results are empty again."
