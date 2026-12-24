# common.sh -- one place for the folder, the Python environment and the fast switch.
# Every step sources this first. env.local (gitignored) may move the venv.
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$D/env.local" ] && . "$D/env.local"
ASF_VENV="${ASF_VENV:-$D/.venv}"
PY="$ASF_VENV/bin/python3"
[ -x "$PY" ] || PY="$(command -v python3)"
MODEL="mlx-community/Qwen2.5-1.5B-Instruct-4bit"
FAST="${FAST:-0}"
[ -t 0 ] || FAST=1
export FAST
