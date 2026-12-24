# ai.sh -- which AI answers. Copied from the session 3 example, its retry kept, no tools: it can only talk.
# It asks with --output-format json so the caller gets the answer text and the real token
# usage (input, cached, output). A call that hangs is stopped and tried again, 3 times at most.
ai_json() {
  local cmd out try
  if [ -x "$HOME/tools/claude-glm" ]; then
    cmd=(env GLM_SLOTS="${GLM_SLOTS:-3}" GLM_SLOT_DIR="${GLM_SLOT_DIR:-/tmp/glm-live-demo}" "$HOME/tools/claude-glm" --model glm-5.3-flash --strict-mcp-config)
  else
    cmd=(claude)
  fi
  for try in 1 2 3; do
    out=$(perl -e 'alarm shift; exec @ARGV' "${AI_SECONDS:-55}" "${cmd[@]}" --tools "" --output-format json "$@" 2>/dev/null < /dev/null)
    [ -n "$out" ] && { printf '%s\n' "$out"; return 0; }
  done
  return 1
}
