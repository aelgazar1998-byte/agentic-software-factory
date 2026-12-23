#!/bin/bash
cd "$(dirname "$0")" || exit 1
source ./common.sh
echo "THE OWNER CHANGES THE POLICY in refunds.txt"
echo "  before: $(grep -m1 'restocking fee' docs/refunds.txt | grep -oE '^A \$[0-9]+ restocking fee')"
python3 - <<'PY'
import re
p = "docs/refunds.txt"
t = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write(re.sub(r"\$\d+ restocking fee", "$9 restocking fee", t))
PY
echo "  after:  $(grep -oE '^A \$[0-9]+ restocking fee' docs/refunds.txt)"
echo "No training. No new code. Search again, ask again."
ask_with_notes answer_new.txt question.txt
