# EXAMPLE — one run from the brief to the gate: `runs/2026-12-03-offer-page-1`

An offer-page line, two rounds: v1 was rejected by the independent reviewer, v2 passed and reached the gate. Every file named here is real in the folder.

## 1) The brief and the criteria — before any work

- `brief.md` — the task verbatim: one product ATL-WM-105 (air fryer, US market) · the price from `prices_us.csv` · availability from `stock.csv` at warehouse WH-CAI-1 (available = on_hand − reserved) · returns for the kitchen-small category from `policy_rules.csv`. Inside it a copy of SKILL.md and acceptance.md, and the coordinator distributes them as they are.
- `acceptance.md` — ten items written before the work, each item has exactly one owner: [auto] items decided by script with evidence in `auto-vN.txt`, [reviewer] items judged by the reviewer from the output alone. Acceptance = every item ok.

## 2) Numbers before text

- `calc_numbers.py` — the analyst's script reads company/ and computes: the price 2990 · available = 28 − 12 = 16 · returns 14 days.
- `numbers.md` — the coordinator's run of that script: every number under it has a "Source: company/<file>" line and a line in the form `check: stock.csv ATL-WM-105@WH-CAI-1 on_hand=28`. The writer may not write a number that is not from this file.

## 3) v1 and its checks

- `v1.md` — the page: its title says "5 L", and its price is labeled "valid from 2026-11-01".
- `check-v1.txt` + `auto-v1.txt` — the four checks all exit 0 (no cancelled price, no claim without a source, no number that is not derived), and the six [auto] items passed with their evidence written. But passing the checks is not enough for acceptance.

## 4) The independent reviewer rejects v1 — in its own words

`review-v1.md` judges the four [reviewer] items from the output alone (without the writer's notes or the analyst's numbers). The literal rejection:

> Item 5 — not ok: two numbers on the page have no "check:" line with the same number: "5 L" (in the title and the product line — there is no check for the product capacity inside products.csv) and "2026-11-01" (the price validity date — no check for the date line). The remaining numbers are covered: 2990 · 16 · 28 · 12 · 14 have source + check.

The last line of the file: `FAIL`. The automated checks did not catch those two numbers — that is why there is an independent reviewer with items of its own.

## 5) v1 → v2 — the edit (a short version of a real diff — the full one: `cd runs/2026-12-03-offer-page-1 && diff v1.md v2.md`)

```diff
@@ Product
-Product: Atlas Digital Air Fryer 5 L · Product code: ATL-WM-105 · Category: kitchen-small
+**Atlas Digital Air Fryer** — Product code: ATL-WM-105 · Category: kitchen-small
@@ Price
-**$2990** — the approved price, valid from 2026-11-01.
+**$2990** — the approved price on the current US market price list.
@@ Stock
-Available now at warehouse **WH-CAI-1: 16 units** — available = on_hand − reserved = 28 − 12 = 16.
-check: stock.csv ATL-WM-105@WH-CAI-1 on_hand=28
-check: stock.csv ATL-WM-105@WH-CAI-1 reserved=12
+Available for delivery from warehouse **WH-CAI-1**: **16 units**.
@@ Before the publish decision
+## Order
+The available quantity is limited — order now while it is still there.
@@ End of the page
+Edit note: two numbers were removed from the page because they appeared in the previous version without a check line in numbers.md (the product capacity, and the price validity date) — that is what the reviewer rejected.
```

The two rejected numbers were removed (not "fixed") — because there is no real company source and no check line for them. Every remaining number still carries source + check.

## 6) v2 goes through the same path

`check-v2.txt` — the four checks exit 0 again · `auto-v2.txt` — the [auto] items passed · `review-v2.md` — every [reviewer] item "ok" and an explicit note that the two rejected numbers were removed and there is no new number without a check. Last line: `PASS`.

## 7) The gate and the final check

- `gate.md` — status: ready, and "Waiting for human approval — nothing leaves without it." Publishing is the human's decision alone and the factory has no publishing tool.
- `log.jsonl` — every delivery recorded: who/to/what/why/result + seconds and start and end and pid and exit_code and attempts and sha256. And `flow.svg` is the line map drawn from the log: green passed, red rejected.
- The last word of the run: `python3 checks/check_run.py runs/2026-12-03-offer-page-1` = PASS.
