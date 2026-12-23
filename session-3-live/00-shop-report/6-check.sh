#!/bin/bash
# 6-check.sh -- does not trust the answer: runs its query again and compares it with the rule
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import json, sqlite3, sys
RULE = "select sum(price-discount) from orders where status='paid' and delivered='yes' and day like '2026-12-%'"
q = lambda s: sqlite3.connect("file:shop.db?mode=ro", uri=True).execute(s).fetchone()[0]
bad = 0
def look(ok, name):
    global bad
    print("  YES  " if ok else "  NO   ", name)
    bad |= not ok
print("Checking the answer...")
try: a = json.load(open("answer.json"))
except OSError: a = {}
n = a.get("number")
look(n is not None, f"there is an answer: ${n}" if n is not None else "there is an answer")
try: again = q(a["sql"])
except (KeyError, sqlite3.Error): again = None
look(n is not None and again == n, f"the database gives the same number: ${again}" if again is not None else "the database gives the same number")
look(n == q(RULE), "the number follows the rule")
print("\nRESULT:", "FAIL" if bad else "PASS")
sys.exit(int(bad))
PY
