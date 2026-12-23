# ai.sh -- which AI runs the steps. Uses the GLM launcher if it is on this machine, else Claude Code.
ai() {
  if [ -x "$HOME/tools/claude-glm" ]; then
    GLM_SLOTS=1 GLM_SLOT_DIR=/tmp/glm-live-demo "$HOME/tools/claude-glm" --model glm-5.3-flash --strict-mcp-config --permission-mode acceptEdits "$@" 2>/dev/null < /dev/null
  else
    claude --permission-mode acceptEdits "$@" 2>/dev/null < /dev/null
  fi
}
