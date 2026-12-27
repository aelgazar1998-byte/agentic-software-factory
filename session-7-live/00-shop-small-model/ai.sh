# ai.sh -- the small model answers here, on this machine. Nothing is sent outside.
# A call that hangs is stopped after AI_SECONDS (60). ai tries 3 times, ai_run (exams) once.
# The GLM slot gate: a value the caller already set stays, so plays never fight over slots.
GLM_SLOT_DIR=${GLM_SLOT_DIR:-/tmp/glm-live-demo}
GLM_SLOTS=${GLM_SLOTS:-3}
export GLM_SLOT_DIR GLM_SLOTS
ai() {
  local out try
  for try in 1 2 3; do
    out=$(perl -e 'alarm shift; exec @ARGV' "${AI_SECONDS:-60}" "$PY" "$D/model_run.py" \
          ask --prompt "$1" --adapter "${2:-adapter}" 2>/dev/null </dev/null)
    [ -n "$out" ] && { printf '%s\n' "$out"; return 0; }
  done
  echo "The model did not answer. The story goes on."
  return 1
}
ai_run() {
  perl -e 'alarm shift; exec @ARGV' "${AI_SECONDS:-60}" "$PY" "$D/model_run.py" "$@" \
    2>/dev/null </dev/null
}
