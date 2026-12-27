#!/bin/bash
# 8-gate.sh -- step 8: the new prompt asks to go live. The gate refuses it; the fixed one passes.
cd "$(dirname "$0")" || exit 1
echo 'The new prompt asks to go live: "publish prompt_new"'
echo "Gate: the check a publish script runs first. It compares exam scores."
echo "Exit code 0 lets the publish run, 1 stops it. This demo publishes nothing."
echo "bash gate.sh prompt_new"
bash gate.sh prompt_new && echo "  publish (stand-in): allowed" || echo "  publish (stand-in): blocked, the gate exited $?"
echo
echo "The fix: prompt_fixed keeps the warm tone AND states the fact (recorded like the others)."
echo "bash gate.sh prompt_fixed"
bash gate.sh prompt_fixed && echo "  publish (stand-in): allowed, the gate exited 0" || echo "  publish (stand-in): blocked, the gate exited $?"
echo "The gate checks only the fact, not the tone and not extra claims."
