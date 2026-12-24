#!/bin/bash
# 8-gate.sh -- step 8: the new prompt asks to go live. The gate refuses it; the fixed one passes.
cd "$(dirname "$0")" || exit 1
echo 'The new prompt asks to go live: "publish prompt_new"'
echo "Gate: the last check before a prompt goes live. It compares exam scores."
echo "bash gate.sh prompt_new"
bash gate.sh prompt_new
echo
echo "The fix: prompt_fixed keeps the warm tone AND states the fact (recorded like the others)."
echo "bash gate.sh prompt_fixed"
bash gate.sh prompt_fixed
