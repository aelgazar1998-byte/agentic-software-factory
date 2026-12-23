#!/bin/bash
# 0-start.sh -- clean start: new database, no rule, no answer
cd "$(dirname "$0")" || exit 1
rm -f shop.db rule.txt answer.json
python3 - <<'PY'
import sqlite3
P, R = "paid", "refunded"
rows = [(1,"02",49,0,P,"yes"),(2,"04",98,10,P,"yes"),(3,"05",49,0,R,"no"),(4,"08",147,20,P,"yes"),(5,"09",49,0,P,"yes"),
        (6,"12",98,10,R,"no"),(7,"14",49,5,P,"yes"),(8,"17",98,0,P,"yes"),(9,"19",49,0,P,"no"),(10,"21",147,20,P,"no")]
c = sqlite3.connect("shop.db")
c.execute("create table orders(order_no integer, day text, price integer, discount integer, status text, delivered text)")
c.executemany("insert into orders values(?,?,?,?,?,?)", [(n, "2026-12-" + d, p, x, s, v) for n, d, p, x, s, v in rows])
c.commit()
PY
if [ -x "$HOME/tools/claude-glm" ] || command -v claude >/dev/null; then echo "AI: ready"; else echo "AI: MISSING, install Claude Code first"; fi
echo "Database: ready, 10 orders"
echo "Start with: bash 1-owner.sh"
