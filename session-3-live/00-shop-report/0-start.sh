#!/bin/bash
# 0-start.sh -- clean start: new database, no rule, no answer
cd "$(dirname "$0")" || exit 1
rm -f shop.db rule.txt answer.json
python3 - <<'PY'
import sqlite3
rows = [(1,"02",49,0,"delivered"),(2,"04",98,10,"delivered"),(3,"05",49,0,"refunded"),(4,"08",147,20,"delivered"),(5,"09",49,0,"delivered"),
        (6,"12",98,10,"refunded"),(7,"14",49,5,"delivered"),(8,"17",98,0,"delivered"),(9,"19",49,0,"paid"),(10,"21",147,20,"paid")]
c = sqlite3.connect("shop.db")
c.execute("create table orders(order_no integer, day text, price integer, discount integer, status text)")
c.executemany("insert into orders values(?,?,?,?,?)", [(n, "2026-12-" + d, p, x, s) for n, d, p, x, s in rows])
c.commit()
PY
if [ -x "$HOME/tools/claude-glm" ] || command -v claude >/dev/null; then echo "AI: ready"; else echo "AI: MISSING, install Claude Code first"; fi
echo "Database: ready, 10 orders"
echo "Start with: bash 1-owner.sh"
