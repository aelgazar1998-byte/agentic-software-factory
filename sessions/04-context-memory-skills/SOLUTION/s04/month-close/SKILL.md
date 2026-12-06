---
name: month-close
line: finance — a month-close memo: revenue, expenses, and the close status straight from the company files
---

# Line month-close (finance)

## Goal
A one-page month-close memo for one month: revenue per market, expenses per market, the orders count, and the close status — every number recomputed by a script from the company files, never retyped.

## Inputs
- `company/finance/month_close.csv` — the month rows: revenue_us_usd, revenue_uk_usd, expenses_us_usd, expenses_uk_usd, orders_count, status.
- `company/expenses.csv` — the monthly expense lines to cross-check the expenses total.
- `company/policies.md` — what may and may not be said about an unclosed month.

## Steps
1. The coordinator writes brief.md with the month (for example 2026-11) and copies acceptance.md into the run folder before any work.
2. Agent `analyst`: a script that reads the month row, recomputes the four totals and the orders count, cross-checks the expenses total against `company/expenses.csv`, and writes numbers.md with a `check:` line per number.
3. Agent `writer` writes `v1.md` (the memo) from the numbers.md numbers only, and keeps the status wording exactly as the CSV holds it (a month marked "provisional" stays provisional).
4. The checks: `check_old_refs` + `check_claims` + `check_numbers` → check-v1.txt.
5. Agent `reviewer` → review-v1.md. If FAIL → v2.md (capped at 3 rounds).
6. gate.md: sending the memo to the owners is the human's decision alone.

## Acceptance
- Every number in the memo = the recomputed value from `company/finance/month_close.csv` (a `check:` line per number, recomputed by `check_numbers`).
- The status line quotes the CSV status verbatim — no "closed" for a provisional month.
- The memo cites no file missing from `company/index.json`.
- `checks/check_run.py` returns PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (sending).
