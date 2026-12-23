#!/bin/bash
# 2-orders.sh -- show every order in the database
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import sqlite3
print("ORDER  DAY         PRICE  DISCOUNT  STATUS    DELIVERED")
for n, d, p, x, s, v in sqlite3.connect("file:shop.db?mode=ro", uri=True).execute("select * from orders"):
    print(f"{n:<6} {d}  ${p:<5} ${x:<8} {s:<9} {v}")
PY
