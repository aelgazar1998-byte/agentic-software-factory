#!/bin/bash
# 5-rule.sh -- the owner decides once, and the decision is written down
cd "$(dirname "$0")" || exit 1
cat > rule.txt <<'TXT'
WORD:    revenue
MEANING: delivered orders only, price minus discount. Paid but not delivered yet does not count.
OWNER:   the shop owner
TXT
echo "THE RULE"
echo
cat rule.txt
