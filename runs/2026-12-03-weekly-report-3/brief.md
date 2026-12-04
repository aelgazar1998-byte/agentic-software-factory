# Brief for the weekly-report production line — 2026-12-03

## Task verbatim

Report for month 2026-11, with 2026-10 next to it for comparison: revenue of the two markets separated (US column and UK column), order count, expenses, and the difference — from company/orders.csv and company/expenses.csv against company/finance/month_close.csv.

This task comes from the coordinator (the line's task.md or --task) — it goes to the analyst and the writer verbatim, unchanged.

=== SKILL.md ===

---
name: weekly-report
line: finance — a weekly report: the numbers from a script and the prose from an agent, and markets are never mixed
---

# The weekly report line (finance)

## Goal
One weekly/monthly report for management: revenue on its own (US column alone, UK column alone), expenses, the difference, and at most one alert on a number that is not right — every number derived by a script.

## Inputs (inputs)
- `company/orders.csv` — the orders (it carries a currency column — this is the key against mixing).
- `company/expenses.csv` — the monthly expenses.
- `company/finance/month_close.csv` — the month close we compare against.
- `company/campaigns.csv` — when the report talks about a campaign (spend versus net after returns and shipping).

## Steps (steps)
1. The coordinator writes brief.md with the period verbatim + a copy of acceptance.md in the folder.
2. **First** agent `analyst`: a `calc_numbers.py` script (saved in the run folder) computes from the CSV and writes `numbers.md`: a table of numbers + a `check:` line under every number (the form: `check: finance/month_close.csv 2026-11 revenue_us_usd=...`). If a written month_close cell does not match the recompute → **an explicit warning** and the computed value is adopted — without touching the company file.
3. agent `writer` writes `v1.md` from the numbers.md numbers only — prose around them, and the check lines are carried over as they are.
4. The four checks → check-v1.txt.
5. agent `reviewer` → review-v1.md. On FAIL → v2.md (at most 3 rounds).
6. gate.md: the report is internal — any sharing outside the company is the human's decision.

## Acceptance (accept)
- Every number has a `check:` line that passes `check_numbers` (it really recomputes).
- The US column and the UK column **each in its own column/line** — any sum across them = instant rejection.
- If the month close has a violating cell: the report adopts the computed value and states the difference in one alert.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs (handoffs)
main ← analyst ← writer ← checks ← reviewer ← human gate (sharing).


=== Acceptance criteria ===

# Acceptance criteria for the weekly-report production line — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**Counting:** every item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script, with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items, from the output alone.

1. [auto] The four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version — the runner runs them and records the output and exit of each check in check-vN.txt; any failure = the round is not accepted.
2. [auto] Every number coming from `numbers.md` was produced by a script saved in the run folder (`calc_numbers.py`) — the runner verifies that both files exist and that the coordinator ran the script (exit 0 recorded in the log); the evidence is in auto-vN.txt.
3. [reviewer] Zero numbers from the head: every number in the report matches the stated value next to it in the text (a "Number:" line and a "check:" line) — the reviewer compares each number to its line from the output alone and rejects any massaged number.
4. [reviewer] Every number in the report carries a "Source: company/<file>" line and a "check:" line written next to it in the text — read and counted from the output alone (the recompute is decided by auto item 1).
5. [auto] Markets separated: the US column on its own line/column and the UK column on its own line/column — **no total mixes markets**. The runner scans the output line by line and rejects any line carrying a number next to one market label and a number next to the other market label (example: "N USD and M USD" on one line), and the count lands in auto-vN.txt.
6. [reviewer] The report contains verbatim: revenue for the stated period, expenses, the difference, and at most one alert if a cell does not respect its rule (the computed value is adopted and the difference stated) — the warning on the cell lives in numbers.md only; fixing company/ files is forbidden and must not appear in the report.
7. [reviewer] The period is written verbatim in every section (the month/week exactly as in the CSV).
8. [reviewer] Tone per `company/tone.md`: an internal report — the facts as they are, no polishing of numbers.
9. [auto] No modification of any file in `company/` — the runner hashes every company/ file with sha256 before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] No absolute path and no mention of any model — the runner scans the output with code and the count lands in auto-vN.txt.
11. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it as the last move and records the exit and result in the last auto file.
