# Brief for the weekly-report line — 2026-12-03

## Task verbatim

A report for month 2026-11, with 2026-10 next to it for comparison: US-market and UK-market revenue kept separate, the order count, the expenses, and the difference — from company/orders.csv and company/expenses.csv against company/finance/month_close.csv.

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer verbatim, as-is.

=== SKILL.md ===

---
name: weekly-report
line: finance — a weekly report: the numbers from a script, the words from an agent, and the markets never mixed
---

# The weekly report line (finance)

## Goal
One weekly/monthly report for management: revenue on its own (US market alone, UK market alone), expenses, difference, and one warning on a number that is off — every number derived by a script.

## Inputs
- `company/orders.csv` — the orders (it has a currency column — that is the key against mixing).
- `company/expenses.csv` — the monthly expenses.
- `company/finance/month_close.csv` — the month close we compare against.
- `company/campaigns.csv` — if the report talks about a campaign (spend vs the net after returns and shipping).

## Steps
1. The coordinator writes brief.md with the period verbatim + a copy of acceptance.md in the folder.
2. **First** agent `analyst`: a `calc_numbers.py` script (saved in the run folder) computes from the CSVs and writes `numbers.md`: a table of numbers + a `check:` line under every number (the format: `check: finance/month_close.csv 2026-11 revenue_us_usd=...`). If the written month_close column does not match the recompute → an **explicit warning** and the computed value wins — the company file is never touched.
3. agent `writer` writes `v1.md` from the numbers.md numbers only — words around them, and the check lines carried over as they are.
4. the four checks → check-v1.txt.
5. agent `reviewer` → review-v1.md. On FAIL → v2.md (3 rounds max).
6. gate.md: the report is internal — any sharing outside the company is the human's decision.

## Accept
- every number has a `check:` line that passes `check_numbers` (it really recomputes).
- the US market and the UK market **each in their own column/line** — any total across them = instant reject.
- if the month close has a cell that breaks the rule: the report uses the computed value and states the gap in one warning.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (sharing).


=== Acceptance criteria ===

# Acceptance criteria for the weekly-report line — written before the work, checked after it

Every item has one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Count:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with the evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] the four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version — the runner runs them and records each check's output and exit in check-vN.txt; any failure = the round is not accepted.
2. [auto] every number comes from `numbers.md` produced by a script saved in the run folder (`calc_numbers.py`) — the runner verifies that both files exist and that the coordinator ran the script (exit 0 recorded in the log); the evidence is in auto-vN.txt.
3. [reviewer] zero numbers from the head: every number in the report matches the value declared next to it in the text (a "Number:" line and a `check:` line) — the reviewer compares the number with its line from the output alone and rejects any massaged number.
4. [reviewer] every number in the report carries a "Source: company/<file>" line and a `check:` line written next to it in the text — read and counted from the output alone (the recompute is decided by auto item 1).
5. [auto] markets kept apart: the US market in its own line/column and the UK market in its own line/column — **no total mixes markets**. The runner scans the output line by line and rejects any line carrying a US-market number and a UK-market number together, and the count lands in auto-vN.txt.
6. [reviewer] the report contains verbatim: the revenue for the stated period, the expenses, the difference, and at most one warning if a cell breaks its rule (the computed value wins and the gap is stated) — the cell warning belongs in numbers.md only; fixing company/ files must never be written in the report.
7. [reviewer] the period is written verbatim in every section (the month/week exactly as in the CSV).
8. [reviewer] the tone follows `company/tone.md`: an internal report — the facts as they are, no massaging of numbers.
9. [auto] no file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] no absolute path and no model name — the runner scans the output in code and the count lands in auto-vN.txt.
11. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
