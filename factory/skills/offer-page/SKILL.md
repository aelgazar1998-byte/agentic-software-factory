---
name: offer-page
line: marketing — an offer page: price, stock, and policy must match the company files
---

# The offer page line (marketing)

## Goal
A publish-ready offer page for one product: a headline, an approved price, a real availability state, and a short return policy — every number in it matching the company files.

## Inputs
- `company/prices_us.csv` — the approved price (US market). `company/prices_uk.csv` for the UK market.
- `company/stock.csv` — true available = on_hand − reserved (for the warehouse serving the offer).
- `company/policy_rules.csv` + `company/policies.md` — return windows.
- `company/tone.md` — the tone.

## Steps
1. The coordinator writes brief.md with the product and the market (US/UK) and copies acceptance.md into the run folder before any work.
2. **First** agent `analyst`: a script that computes for the requested product — the approved price, the available stock (`sku@warehouse`), the return window — and writes `numbers.md` with `check:` lines (format: `check: stock.csv ATL-AC-030@WH-CAI-1 available=18`).
3. Agent `writer` writes `v1.md` (the page) from the numbers.md numbers only — the price, stock, and policy without change.
4. The four checks: `check_old_refs` (catches a cancelled price like 2490) + `check_claims` + `check_numbers` + `check_policy` → check-v1.txt.
5. Agent `reviewer` → review-v1.md. If FAIL → v2.md (capped at 3 rounds).
6. gate.md: **publishing is the human's decision alone** — the factory has no publishing tool at all.

## Acceptance
- The price on the page = today's approved price on the price list, verbatim (any other price = reject).
- Every availability number = on_hand − reserved computed by a script (not "available" from your head).
- The return policy shortened to the same windows as policy_rules.csv.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (publishing).
