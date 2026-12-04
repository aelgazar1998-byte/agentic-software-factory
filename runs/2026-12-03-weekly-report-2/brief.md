# weekly-report line brief — 2026-12-03

## Task verbatim

Report for month 2026-11, with 2026-10 beside it for comparison: US-market and UK-market revenue separated, the order count, the expenses, and the difference — from company/orders.csv and company/expenses.csv against company/finance/month_close.csv.

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer verbatim.

=== SKILL.md ===

---
name: weekly-report
line: finance — weekly report: numbers by script, prose by an agent, and the markets never mix
---

# The weekly report line (finance)

## Goal
One weekly/monthly report for management: revenue by itself (US market on its own, UK market on its own), expenses, the difference, and at most one alert on a number that is not right — every number derived by a script.

## Inputs
- `company/orders.csv` — the orders (its currency column marks the market — the key against mixing).
- `company/expenses.csv` — the monthly expenses.
- `company/finance/month_close.csv` — the month close we compare against.
- `company/campaigns.csv` — when the report talks about a campaign (spend vs the net after returns and shipping).

## Steps
1. The coordinator writes brief.md with the period verbatim + a copy of acceptance.md in the folder.
2. **First** agent `analyst`: a `calc_numbers.py` script (saved in the run folder) computes from the CSVs and writes `numbers.md`: a table of numbers + a `check:` line under every number (format: `check: finance/month_close.csv 2026-11 revenue_us_usd=...`). If a written month_close column does not match the recompute → **an explicit warning** and the computed value is adopted — the company file is never touched.
3. agent `writer` writes `v1.md` from the numbers.md numbers only — prose around them, and the check lines travel as they are.
4. The four checks → check-v1.txt.
5. agent `reviewer` → review-v1.md. On FAIL → v2.md (3 rounds max).
6. gate.md: the report is internal — any sharing outside the company is the human's decision.

## Accept
- every number has a `check:` line that passes `check_numbers` (it really recomputes).
- US and UK markets **each in its own column/line** — any addition across them = instant rejection.
- if a month-close cell violates: the report adopts the computed value and explains the difference in one alert.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (the sharing).


=== Acceptance criteria ===

# weekly-report line acceptance criteria — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items from the output alone.

1. [auto] the four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version — the runner runs them and records the output and the exit of each check in check-vN.txt; any failure = the round is not accepted.
2. [auto] every number comes from `numbers.md`, produced by a script saved in the run folder (`calc_numbers.py`) — the runner confirms both files exist and that the coordinator ran the script (exit 0 recorded in the log), with the evidence in auto-vN.txt.
3. [reviewer] zero numbers from the head: every number in the report matches the value stated next to it in the text (the "Number:" line and the `check:` line) — the reviewer compares each number against its line from the output alone, and rejects any massaged number.
4. [reviewer] every number in the report carries a "Source: company/<file>" line and a `check:` line written next to it in the text — read and counted from the output alone (the recompute is decided by auto item 1).
5. [auto] the markets are separated: US in one line/column and UK in another — **no total mixes markets**. The runner scans the output line by line and rejects any line carrying a number next to one market and a number next to the other (example: "N USD US" and "M USD UK" on one line), and the count lands in auto-vN.txt.
6. [reviewer] the report contains exactly: revenue for the stated period, the expenses, the difference, and at most one alert if a cell does not follow its rule (the computed value is adopted and the difference explained) — the warning about the cell lives only in numbers.md; fixing company/ files must not appear in the report.
7. [reviewer] the period is written verbatim in every section (the month/week as it is in the CSV).
8. [reviewer] the tone follows `company/tone.md`: an internal report — facts as they are, no dressing up numbers.
9. [auto] no file in `company/` is modified — the runner measures the sha256 of every company/ file before and after the run and they must be equal, with the comparison recorded in auto-vN.txt.
10. [auto] no absolute path and no model mention — the runner scans the output with code and the count lands in auto-vN.txt.
11. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records its exit and result in the last auto file.
