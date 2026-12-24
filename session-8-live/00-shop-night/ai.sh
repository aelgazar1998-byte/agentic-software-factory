# ai.sh -- which AI answers. Uses the GLM launcher if it is on this machine, else Claude Code. No tools: it can only talk.
# A call that hangs is stopped after AI_SECONDS and tried again, 3 times at most.
ai() {
  local cmd out try
  if [ -x "$HOME/tools/claude-glm" ]; then
    mkdir -p "${CLAUDE_GLM_CONFIG_DIR:-${TMPDIR:-/tmp}/glmcfg}"
    cmd=(env CLAUDE_GLM_CONFIG_DIR="${CLAUDE_GLM_CONFIG_DIR:-${TMPDIR:-/tmp}/glmcfg}" GLM_SLOTS="${GLM_SLOTS:-3}" GLM_SLOT_DIR="${GLM_SLOT_DIR:-/tmp/glm-live-demo}" "$HOME/tools/claude-glm" --model glm-5.3-flash --strict-mcp-config)
  else
    cmd=(claude)
  fi
  for try in 1 2 3; do
    out=$(perl -e 'alarm shift; exec @ARGV' "${AI_SECONDS:-45}" "${cmd[@]}" -p "$@" --tools "" 2>/dev/null < /dev/null)
    [ -n "$out" ] && { printf '%s\n' "$out"; return 0; }
  done
  return 1
}
