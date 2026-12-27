#!/bin/bash
# gate.sh -- the go-live gate. Rule: a prompt goes live only if its score on the
# golden set is not lower than the old prompt's score.  usage: bash gate.sh <prompt name>
# exit 0 = accepted, exit 1 = refused (or no score): a publish script runs only on 0.
cd "$(dirname "$0")" || exit 1
p="$(echo "${1:-}" | sed 's/^prompt_//')"
case "$p" in old|new|fixed) ;; *) echo "usage: bash gate.sh old|new|fixed"; exit 1 ;; esac
python3 -B - "$p" <<'PY'
import sys
sys.path.insert(0, ".")
from lib import score
name = sys.argv[1]
po, n = score("old", lambda c: True)
pn, _ = score(name, lambda c: True)
print(f"  old prompt: {po} of {n}    {name} prompt: {pn} of {n}")
if pn >= po:
    print(f"  ACCEPTED: the {name} prompt scores at least as high as the old one.")
else:
    print(f"  REFUSED: the {name} prompt scores lower than the old one.")
    sys.exit(1)
PY
