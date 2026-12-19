#!/usr/bin/env python3
# gate.py - use Z3 to prove the free-shipping rule never loses the shop money.
# run: .venv/bin/python gate.py before   (or after; usually via ./prove.sh)
import sys
from z3 import Optimize, Int, If, sat, unsat, unknown

LOW, HIGH = 50, 999   # whole list prices, in dollars
SHIP = 5000           # free shipping costs the shop 50 dollars, in cents
FREE_AT = 40000       # 400 dollars, in cents

def brute(after):
    """Hand-count losing prices, so every number printed is measured."""
    losing = []
    for L in range(LOW, HIGH + 1):
        paid = L * 70    # cents: 30 percent off list
        cost = L * 60    # cents: 60 percent of list
        free = paid >= FREE_AT if after else L * 100 >= FREE_AT
        if paid - cost - (SHIP if free else 0) < 0:
            losing.append(L)
    return losing

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("before", "after"):
        print("usage: gate.py before|after")
        return 2
    after = mode == "after"
    rule = "DISCOUNTED price >= $400" if after else "LIST price >= $400"
    print("rule: free shipping when %s" % rule)
    price = Int("list_price")
    paid = price * 70   # cents, integer math only
    cost = price * 60
    free = paid >= FREE_AT if after else price * 100 >= FREE_AT
    s = Optimize()
    s.add(price >= LOW, price <= HIGH)
    s.add(paid - cost - If(free, SHIP, 0) < 0)
    s.minimize(price)
    got = s.check()
    if got == unknown:
        print("UNKNOWN: solver gave up")
        return 2
    losing = brute(after)
    if got == sat:
        L = s.model()[price].as_long()
        free = L * 70 >= FREE_AT if after else L * 100 >= FREE_AT
        profit = 10 * L - (SHIP if free else 0)   # cents
        print("COUNTEREXAMPLE")
        print("price: $%d list" % L)
        print("paid:  $%.2f (30 percent off)" % (L * 0.7))
        print("loss:  $%.2f per order" % (-profit / 100))
        print("%d losing prices (counted over $%d..$%d)" % (len(losing), LOW, HIGH))
        return 1
    print("PROVEN")
    print("%d losing prices (counted over $%d..$%d)" % (len(losing), LOW, HIGH))
    return 0

if __name__ == "__main__":
    sys.exit(main())
