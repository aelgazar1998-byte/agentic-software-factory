# weekly-report line brief — 2026-12-03

The task verbatim from SKILL.md, and the acceptance criteria as a copy beside it in acceptance.md.

---
name: weekly-report
line: finance — a weekly report: numbers from a script and prose from an agent, and markets are never mixed
---

# The weekly report line (finance)

## Goal
One weekly/monthly report for management: revenue by itself (US market alone, UK market alone), expenses, the difference, and one alert on a wrong number — every number derived by a script.

## Inputs
- `company/orders.csv` — the orders (it carries a currency column — that is the key against mixing).
- `company/expenses.csv` — the monthly expenses.
- `company/finance/month_close.csv` — the close we compare against.
- `company/campaigns.csv` — if the report discusses a campaign (spend versus the net after returns and shipping).

## Steps
1. The coordinator writes brief.md with the period verbatim + a copy of acceptance.md in the folder.
2. **First** agent `analyst`: a script `calc_numbers.py` (saved in the run folder) computes from the CSV and writes `numbers.md`: a numbers table + a `check:` line under every number (format: `check: finance/month_close.csv 2026-11 revenue_us_usd=...`). If the column written in month_close does not match the recompute → an **explicit warning** and adopting the computed value — without touching the company file.
3. agent `writer` writes `v1.md` from the numbers.md numbers only — the prose is around them, and the check lines travel as they are.
4. The four checks → check-v1.txt.
5. agent `reviewer` → review-v1.md. If FAIL → v2.md (3 rounds max).
6. gate.md: the report is internal — any sharing outside the company is the human's decision.

## Accept
- Every number has a `check:` line that passes `check_numbers` (it really recomputes).
- The US market and the UK market **each in its own column/line** — any sum across them = immediate reject.
- If the month close has a violating cell: the report adopts the computed value and states the difference in one alert.
- `python3 checks/check_run.py <run-folder>` = PASS.

## Handoffs
main ← analyst ← writer ← checks ← reviewer ← human gate (sharing).


=== Acceptance criteria ===

# acceptance criteria for the weekly-report line — written before the work, counted after it

Every item has exactly one owner: [auto] the script, [reviewer] the independent reviewer.
The coordinator hands this file to the writer before the work; a copy stays in the run folder, and the reviewer judges item by item.
**The count:** each item = one verdict (ok / not ok + the reason). Approval = every item ok. [auto] items are decided by the script with evidence written in auto-vN.txt, and the reviewer judges only the [reviewer] items, from the output alone.

1. [auto] The four checks (`check_old_refs` / `check_claims` / `check_numbers` / `check_policy`) exit 0 on the final version — the runner runs them, records each check's output and exit in check-vN.txt, and any failure = the round is not accepted.
2. [auto] Every number coming from `numbers.md` was produced by a script saved in the run folder (`calc_numbers.py`) — the runner verifies both files exist and that the coordinator ran the script (exit 0 recorded in the log), and the evidence is in auto-vN.txt.
3. [reviewer] Zero numbers from your head: every number in the report matches the value stated next to it in the text (a "Number:" line and a `check:` line) — the reviewer compares the number with its line from the output alone, and rejects any massaged number.
4. [reviewer] Every number in the report has a "Source: company/<file>" line and a `check:` line written next to it in the text — read and counted from the output alone (the recompute is decided by auto item 1).
5. [auto] Markets are separated: the US market on its own line/column and the UK market on its own line/column — **no number is a total across two markets**. The runner scans the output line by line and rejects any line carrying a number tagged with one market and a number tagged with the other (for example: "N US and M UK" on one line), and the count is in auto-vN.txt.
6. [reviewer] The report contains verbatim: the revenue for the stated period, the expenses, the difference, and at most one alert if a cell does not respect its rule (it adopts the computed value and states the difference) — the warning about the cell belongs in numbers.md only, and fixing company/ files is forbidden and must not appear in the report.
7. [reviewer] The period is written verbatim in every section (the month/week exactly as in the CSV).
8. [reviewer] The tone follows `company/tone.md`: an internal report — the truth as it is, no beautifying numbers.
9. [auto] No file in `company/` is modified — the runner measures sha256 of every company/ file before and after the run and they must be equal; the comparison is recorded in auto-vN.txt.
10. [auto] No absolute path and no model mention — the runner scans the output in code, and the count is in auto-vN.txt.
11. [auto] `python3 checks/check_run.py <run-folder>` as the last move = PASS — the runner runs it last and records its exit and result in the last auto file.
