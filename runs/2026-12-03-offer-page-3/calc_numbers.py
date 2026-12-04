#!/usr/bin/env python3
"""calc_numbers — computes the offer-page line numbers from company/ files. No number from your head.

Product: ATL-WM-105 (Atlas Digital Air Fryer 5 L) — market: US.
- The approved price from prices_us.csv (valid_from must be <= today, and the file current).
- Availability from stock.csv at warehouse WH-CAI-1: available = on_hand − reserved (computed here).
- The return policy for category kitchen-small from policy_rules.csv.

Writes numbers.md in its own folder. Under every number:
    Source: company/<file>
    check: <file.csv> <key> <column>=<number>
and check_numbers recomputes from company/ — any number not derived is rejected.
"""
import csv
import json
import sys
from datetime import date
from pathlib import Path

RUN_DIR = Path(__file__).resolve().parent
ROOT = RUN_DIR.parent.parent      # runs/<folder> ← ← the factory root
COMPANY = ROOT / "company"

SKU = "ATL-WM-105"
WAREHOUSE = "WH-CAI-1"
CATEGORY = "kitchen-small"


def rows(name):
    with open(COMPANY / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pick(name, **conds):
    for r in rows(name):
        if all(r.get(k) == v for k, v in conds.items()):
            return r
    sys.exit("FAIL — no row %s in company/%s" % (conds, name))


def must_be_current(name):
    idx = json.loads((COMPANY / "index.json").read_text(encoding="utf-8"))
    st = idx.get("files", {}).get(name, {}).get("status")
    if st != "current":
        sys.exit("FAIL — company/%s has status %r and using a non-current file is forbidden" % (name, st))


def main():
    today = date.today().isoformat()
    for name in ("prices_us.csv", "stock.csv", "policy_rules.csv"):
        must_be_current(name)

    # 1) the approved price (US market)
    p = pick("prices_us.csv", sku=SKU)
    price = int(p["price_usd"])
    if p["valid_from"] > today:
        sys.exit("FAIL — the price for %s takes effect on %s, which is after today %s"
                 % (SKU, p["valid_from"], today))

    # 2) availability at the warehouse = on_hand − reserved
    s = pick("stock.csv", sku=SKU, warehouse=WAREHOUSE)
    on_hand = int(s["on_hand"])
    reserved = int(s["reserved"])
    available = on_hand - reserved
    if s.get("available") not in (None, "") and int(s["available"]) != available:
        print("Warning: the available field in the file says %s while the computed value is %d — the computed value is the approved one."
              % (s["available"], available))

    # 3) the return policy for the category
    pol = pick("policy_rules.csv", category=CATEGORY)
    window = int(pol["return_window_days"])
    cond = pol["condition"]
    notes = pol["notes"]

    out = """# offer-page line numbers — {sku} (US market) — {today}

| Item | Value |
|---|---|
| Product | {sku} — Atlas Digital Air Fryer 5 L |
| Approved price | ${price} |
| Price valid from | {valid_from} |
| Warehouse | {wh} |
| on_hand | {on_hand} |
| reserved | {reserved} |
| Available (on_hand − reserved) | {available} |
| Return category | {cat} |
| Return window | {window} days |
| Return condition | {cond} |

## Sources and checks

**Approved price: ${price}** (valid from {valid_from})
Source: company/prices_us.csv
check: prices_us.csv {sku} price_usd={price}

**Available at warehouse {wh}: {available} units** = on_hand {on_hand} − reserved {reserved}
Source: company/stock.csv
check: stock.csv {sku}@{wh} on_hand={on_hand}
check: stock.csv {sku}@{wh} reserved={reserved}
check: stock.csv {sku}@{wh} available={available}

**Return window ({cat}): {window} days — condition: {cond}** ({notes})
Source: company/policy_rules.csv
check: policy_rules.csv {cat} return_window_days={window}
""".format(sku=SKU, today=today, price=price, valid_from=p["valid_from"],
           wh=WAREHOUSE, on_hand=on_hand, reserved=reserved,
           available=available, cat=CATEGORY, window=window,
           cond=cond, notes=notes)

    (RUN_DIR / "numbers.md").write_text(out, encoding="utf-8")
    print("PASS — numbers.md written: price=%d, available=%d (%s), return=%d days"
          % (price, available, WAREHOUSE, window))
    return 0


if __name__ == "__main__":
    sys.exit(main())
