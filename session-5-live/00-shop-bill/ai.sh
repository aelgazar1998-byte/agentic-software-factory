# ai.sh -- which AI answers. Copied from the session 3 example, its retry kept, no tools: it can only talk.
# It asks with --output-format json so the caller gets the answer text and the real token
# usage (input, cached, cache write, output). A call that hangs is stopped and tried again,
# AI_TRIES times (3 if not set). AI_BACKUP=1 asks for the second model instead (step 7).
ai_json() {
  local cmd out try glm="$HOME/tools/claude-glm"
  if [ -z "${AI_BACKUP:-}" ] && [ -x "$glm" ]; then
    cmd=(env GLM_SLOTS="${GLM_SLOTS:-3}" GLM_SLOT_DIR="${GLM_SLOT_DIR:-/tmp/glm-live-demo}" "$glm" --model glm-5.3-flash --strict-mcp-config)
  elif [ -z "${AI_BACKUP:-}" ] || [ -x "$glm" ]; then
    cmd=(claude --model claude-haiku-5-5 --strict-mcp-config)  # the only AI here, or GLM's backup
  else
    cmd=(claude --model claude-sonnet-5-6 --strict-mcp-config)  # the backup when there is no GLM
  fi
  for try in $(seq 1 "${AI_TRIES:-3}"); do
    out=$(perl -e 'alarm shift; exec @ARGV' "${AI_SECONDS:-55}" "${cmd[@]}" --tools "" --output-format json "$@" 2>/dev/null < /dev/null)
    [ -n "$out" ] && { printf '%s\n' "$out"; return 0; }
  done
  return 1
}
