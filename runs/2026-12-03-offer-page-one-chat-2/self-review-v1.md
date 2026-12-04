Self-review from the same session — separation here is written instruction, not enforced

Item-by-item review against acceptance.md. The [auto] items carry the verdict "auto" — the script decides them. The [reviewer] items were judged from the output (v1.md) alone, and this reading was done by the same session that wrote it — declared debt.

**Item 1 [auto]** — auto. (run evidence from the same session: `check_numbers` on v1.md gave exit=0 — the price 2990 matches the US market list.)

**Item 2 [auto]** — auto. (same run: the only availability line `check: stock.csv ATL-WM-105@WH-CAI-1 available=16` recomputed exit=0, and the warehouse is named.)

**Item 3 [reviewer]** — ok. The policy line: "Returns within 14 days of delivery — provided the product is unused" matches the kitchen-small row in policy_rules.csv (window 14, condition: unused), and it has a "Source: company/policy_rules.csv" line.

**Item 4 [auto]** — auto. (same run: `check_old_refs` on v1.md gave exit=0 — no old file and no cancelled price in the text.)

**Item 5 [reviewer]** — ok. The page has three numbers and each carries a source and a check line with the same number: the price 2990 (prices_us.csv), availability 16 (stock.csv, key sku@warehouse), the window 14 (policy_rules.csv). The number "5" in the title is part of the product name copied verbatim from products.csv and has a "Source: company/products.csv" line. No other number in the body.

**Item 6 [reviewer]** — ok. The tone is short plain English (sentences of two lines), no exaggeration and no promise beyond policy: no "guaranteed", no guarantee, no shipping dates, and no comparison price.

**Item 7 [reviewer]** — ok. The "publishing decision" section says explicitly: "Publishing is the human's decision alone — the factory does not execute any publishing", and the page is a draft with no publishing tool.

**Item 8 [auto]** — auto. (code scan of v1.md: no absolute path and no model mention — 0 matches.)

**Item 9 [auto]** — auto. (the script is read-only — company/ received no writes.)

**Item 10 [auto]** — auto. (`check_run.py` is the last move in the run — decided by the runner.)

Critical notes (not items):
- "Availability" has no snapshot date/time — stock changes; before actual publishing it must be recomputed from stock.csv at publish time. This run's scope does not close that.
- The "order now" line is absent — the page has no CTA; this is intentional: any delivery promise or ordering channel is not in the company/ files, so it cannot be written.

PASS
