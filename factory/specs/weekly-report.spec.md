# Spec: weekly-report — the financial line, agreed before the missions ran

Filled from the real run `runs/2026-12-03-weekly-report-1`. Every path below exists in
the repo, and every check command was run in a copy of the repo with its real first
output line pasted under the table.

## Goal

One management report for the period 2026-10-01 to 2026-11-29: revenue per currency
(the US currency and the UK currency, each in its own section, never added together), expenses, the difference,
and one alert on any month-close cell that breaks its rule — every number produced by
a saved script (`calc_numbers.py`), none typed from memory.

## Why now

The 2026-10 row in `company/finance/month_close.csv` disagrees with recomputation from
`company/orders.csv`: the written revenue cells do not match the computed values
(both the US cell and the UK cell). Management needs the computed truth for the period
reported as-is now — without anyone editing any `company/` file.

## Approved by

| Name | Role | Date |
|---|---|---|
| factory owner | human gate — approved this page, and later decides at the gate | 2026-12-04 |

## Acceptance

`factory/skills/weekly-report/acceptance.md` — written before the work, counted after
it. A copy traveled inside the run folder (`runs/2026-12-03-weekly-report-1/acceptance.md`)
and the reviewer judged item by item against that copy: see
`runs/2026-12-03-weekly-report-1/review-v1.md` (last line: PASS).

## Missions in order

Mission order = the order the steps appear in `runs/2026-12-03-weekly-report-1/log.jsonl`.

| # | mission | done by (agent file) | takes (input files) | hands over (output file) | waits for (dependency) | check (exact command) |
|---|---|---|---|---|---|---|
| 1 | write brief.md and copy acceptance.md into the run folder | factory/commands/run-line.md | factory/skills/weekly-report/SKILL.md, factory/skills/weekly-report/acceptance.md | runs/2026-12-03-weekly-report-1/brief.md, runs/2026-12-03-weekly-report-1/acceptance.md | nothing | `test -f runs/2026-12-03-weekly-report-1/brief.md && test -f runs/2026-12-03-weekly-report-1/acceptance.md && echo BRIEF_OK` |
| 2 | write the numbers script that computes everything from the company CSVs | factory/agents/analyst.md | runs/2026-12-03-weekly-report-1/brief.md, company/orders.csv, company/expenses.csv, company/finance/month_close.csv | runs/2026-12-03-weekly-report-1/calc_numbers.py | 1 | `python3 runs/2026-12-03-weekly-report-1/calc_numbers.py` |
| 3 | run the script and save the numbers file | factory/commands/run-line.md | runs/2026-12-03-weekly-report-1/calc_numbers.py | runs/2026-12-03-weekly-report-1/numbers.md | 2 | `grep -c "^check: " runs/2026-12-03-weekly-report-1/numbers.md` |
| 4 | write v1.md from numbers.md only, carrying every check line verbatim | factory/agents/writer.md | runs/2026-12-03-weekly-report-1/brief.md, runs/2026-12-03-weekly-report-1/numbers.md, runs/2026-12-03-weekly-report-1/acceptance.md | runs/2026-12-03-weekly-report-1/v1.md | 3 | `python3 checks/check_claims.py runs/2026-12-03-weekly-report-1/v1.md >/dev/null && echo CLAIMS_PASS` |
| 5 | run the four checks on v1.md and record them, plus the automatic acceptance items | factory/commands/run-line.md | runs/2026-12-03-weekly-report-1/v1.md | runs/2026-12-03-weekly-report-1/check-v1.txt, runs/2026-12-03-weekly-report-1/auto-v1.txt | 4 | `for c in check_old_refs check_claims check_numbers check_policy; do python3 checks/$c.py runs/2026-12-03-weekly-report-1/v1.md >/dev/null; if [ $? -ne 0 ]; then exit 1; fi; done && echo FOUR_CHECKS_PASS` |
| 6 | independent review of v1.md against the acceptance copy only | factory/agents/reviewer.md | runs/2026-12-03-weekly-report-1/v1.md, runs/2026-12-03-weekly-report-1/acceptance.md | runs/2026-12-03-weekly-report-1/review-v1.md | 5 | `tail -n 1 runs/2026-12-03-weekly-report-1/review-v1.md` |
| 7 | human gate: explicit yes before anything leaves the company | factory/commands/gate.md (the human owner decides) | runs/2026-12-03-weekly-report-1/review-v1.md | runs/2026-12-03-weekly-report-1/gate.md | 6 | `test -s runs/2026-12-03-weekly-report-1/gate.md && echo GATE_READY` |
| 8 | archive: flow map from the log + the complete-run check as the final word | factory/commands/run-line.md | runs/2026-12-03-weekly-report-1/log.jsonl | runs/2026-12-03-weekly-report-1/flow.mmd, runs/2026-12-03-weekly-report-1/flow.svg | 7 | `python3 checks/check_run.py runs/2026-12-03-weekly-report-1 >/dev/null && echo RUN_COMPLETE_PASS` |

Verified in a copy of the repo (`cp -R business-factory "$TMPDIR/bfh"`, commands run
from the copy root) — real first output line per command, in table order:

1. `BRIEF_OK`
2. `OK: runs/2026-12-03-weekly-report-1/numbers.md`
3. `14`
4. `CLAIMS_PASS`
5. `FOUR_CHECKS_PASS`
6. `PASS`
7. `GATE_READY`
8. `RUN_COMPLETE_PASS`

## Gate

- Reviews: `factory/agents/reviewer.md` judged v1.md item by item against the
  acceptance copy only (it never sees the brief or the writer's notes) — all items
  passed, last line of `runs/2026-12-03-weekly-report-1/review-v1.md` is PASS.
- Then the human owner (`factory/commands/gate.md`) decides: the report is internal,
  and any sharing outside the company is the human's call, not the factory's.
- Blocks: any of the four checks exiting non-zero, any FAIL in the review, any failed
  automatic item in `runs/2026-12-03-weekly-report-1/auto-v1.txt`, any modified
  `company/` file, or a missing explicit human yes.
- State of this run: checks passed, review PASS, `runs/2026-12-03-weekly-report-1/gate.md`
  is waiting for the human approval.

## Status

Read status from `runs/2026-12-03-weekly-report-1/log.jsonl` — 12 JSON lines, one per
step, in mission order (`who` / `to` / `what` / `why` / `result` / `seconds` /
`attempts`):

- Missions 1-6 all have their handover lines in the log with `result` `sent` or
  `passed`; nothing was retried (`attempts` is 1 everywhere).
- The `"what": "gate.md"` line has `result` `waiting` = every mission done, the run is
  waiting on the human.
- `tail -n 1 runs/2026-12-03-weekly-report-1/log.jsonl` — the last line is
  `"what": "check_run"` with `result` `passed`: the complete-run check was the final
  word, so the run is archived as complete.
