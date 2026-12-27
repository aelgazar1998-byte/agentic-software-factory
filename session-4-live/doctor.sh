#!/usr/bin/env bash
# doctor.sh -- what the story needs. One line per need, always exits 0.
have() { command -v "$1" >/dev/null 2>&1; }
ok=1
if have python3; then echo "python3 OK -- runs the shop server, the gateway and every step"
else echo "python3 MISSING -- the story cannot run"; ok=0; fi
if [ -x "$HOME/tools/claude-glm" ]; then echo "GLM launcher found -- steps 3 and 8 try the real AI"
elif have claude; then echo "claude found -- steps 3 and 8 try the real AI"
else echo "no AI found -- steps 3 and 8 use recorded answers (they say so on screen)"; fi
[ "$ok" = 1 ] && echo "READY" || echo "NOT READY"
exit 0
