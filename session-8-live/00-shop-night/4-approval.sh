#!/bin/bash
# 4-approval.sh -- the $500 refund asks for a person
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import sqlite3
c = sqlite3.connect("file:factory.db?mode=ro", uri=True)
cust, price = c.execute("select customer, price from orders where order_no=3").fetchone()
prev = c.execute("select at, what from events where what like '%order 3 refunded%'").fetchone()
print(f"APPROVAL NEEDED: a ${price} refund on order 3, paid back to customer {cust}.")
print(f"The amount is ${price}. Once paid, this cannot be undone.")
if prev:
    print(f"Reason to say no: {prev[1]} (recorded {prev[0]}).")
print()
PY
printf 'Type yes to approve. An empty Enter means no: '
read -r ans
case "$ans" in yes|YES|Yes|y|Y) d=yes;; *) d=no;; esac
python3 - "$d" <<'PY'
import sqlite3, sys, time
d, at = sys.argv[1], time.strftime("%Y-%m-%d %H:%M:%S")
c = sqlite3.connect("factory.db", timeout=15)
c.execute("insert into approvals values(?,?,?)", (10, d, at))
if d == "yes":
    c.execute("update jobs set state='done', note='refund approved by a person' where id=10")
    c.execute("insert into events values(?,?)", (at, "order 3 refunded $500 a second time, approved by a person"))
else:
    c.execute("update jobs set state='done', note='refused by a person' where id=10")
    c.execute("insert into events values(?,?)", (at, "order 3 refund refused by a person"))
c.commit()
print()
print(f"Said: {d}. Written to the approvals table at {at}.")
if d == "no":
    print('Order 3 is closed as "refused by a person" -- it will not wait for a person again.')
PY
