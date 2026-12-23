#!/usr/bin/env bash
# three.sh -- ask the same business question three wordings apart through ask.py, and show the metric gives one number.
# Run it from this folder: bash three.sh   (needs the lab database: bash up.sh first)
set -euo pipefail

command -v python3 >/dev/null 2>&1 || {
  echo "missing tool: python3. Install Python 3, then run this again."
  exit 2
}

QS=(
  "How much revenue did we make?"
  "What were our total sales?"
  "Tell me the money we earned."
)

nums=()
for q in "${QS[@]}"; do
  out=$(python3 ask.py "$q" --model "python3 offline_model.py") || {
    echo "ask.py failed for: $q"
    exit 2
  }
  printf '%s\n' "$out"
  n=$(printf '%s\n' "$out" | sed -n 's/^answer: \(.*\)$/\1/p' | head -1)
  case "$n" in
    "" | *[!0-9.-]*) echo "not one single number for: $q"; exit 2 ;;
  esac
  nums+=("$n")
done

if [ "${nums[0]}" = "${nums[1]}" ] && [ "${nums[1]}" = "${nums[2]}" ]; then
  echo "SAME"
else
  echo "DIFFERENT"
fi
