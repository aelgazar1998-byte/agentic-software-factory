# weekly-report production line brief — 2026-12-03

The task verbatim from SKILL.md, and the acceptance criteria sit next to it in acceptance.md.

---
name: weekly-report
line: finance — a weekly report: numbers by script, prose by an agent, and markets never mixed
---

# The weekly report line (finance)

## Goal
one weekly/monthly report for management: revenue on its own (US market alone, UK market alone), expenses, the difference, and one alert on a wrong number — every number derived by a script.

## Inputs
- `company/orders.csv` — the orders (it carries a currency column — that is the key to keeping markets apart).
- `company/expenses.csv` — the monthly expenses.
- `company/finance/month_close.csv` — the month close we compare against.
- `company/campaigns.csv` — if the report mentions a campaign (spend vs the net after returns and shipping).

## Steps
1. the coordinator writes brief.md with the period verbatim + an acceptance.md copy in the folder.
2. **First** agent `analyst`: a `calc_numbers.py` script (saved in the run folder) computes from the CSVs and writes `numbers.md`: a numbers table + a `check:` line under every number (format: `check: finance/month_close.csv 2026-11 revenue_us_usd=...`). If the stored month_close column does not match the recompute → **an explicit warning** and the computed value is adopted — without touching the company file.
3. agent `writer` writes `v1.md` from the numbers.md numbers only — prose around them, and the check lines move over as they are.
4. the four checks → check-v1.txt.
5. agent `reviewer` → review-v1.md. On FAIL → v2.md (3 rounds max).
6. gate.md: the report is internal — any sharing outside the company is the human's decision.

## Accept
- every number carries a `check:` line that passes `check_numbers` (a real recompute).
- the US market and the UK market **each in its own column/line** — any sum across them = instant rejection.
- if the month close holds a violating cell: the report adopts the computed value and states the difference in one alert.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (the sharing).


=== Acceptance criteria ===

# weekly-report production line acceptance criteria — written before the work, counted after the work

the coordinator hands this file to the writer before the work, a copy lives in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Acceptance = every item ok.

1. the four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version.
2. every number comes from `numbers.md`, produced by a script saved in the run folder (`calc_numbers.py`) — zero numbers from your head.
3. every number carries a `Source: company/<file>` line and a `check:` line that passes `check_numbers`.
4. markets are separated: the US market in its own line/column and the UK market in its own line/column — **no total mixes markets**.
5. the report contains, verbatim: the revenue for the stated period, the expenses, the difference, and one alert at most if a cell does not respect its rule (the computed value is adopted and the difference is stated).
6. the period is written verbatim in every section (month/week as-is in the CSV).
7. tone per `company/tone.md`: an internal report — the truth as-is, no massaging of numbers.
8. no file in `company/` is ever modified — the warning lives in numbers.md only.
9. no absolute path and no model mention.
10. `python3 checks/check_run.py <run-folder>` as the last move = PASS.
