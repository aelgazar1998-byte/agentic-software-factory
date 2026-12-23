#!/bin/bash
# 4-three.sh -- one word, three meanings, three numbers, from the same orders
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import sqlite3
q = sqlite3.connect("file:shop.db?mode=ro", uri=True).execute
print("What does 'revenue' mean?\n")
for name, sql in [("every order", "select sum(price) from orders"),
                  ("not refunded, after discount", "select sum(price-discount) from orders where status<>'refunded'"),
                  ("delivered, after discount", "select sum(price-discount) from orders where status='paid' and delivered='yes'")]:
    print(f"  {name:<30} ${q(sql).fetchone()[0]}")
print("\nSame orders. Three numbers. None of them is a mistake.")
PY
