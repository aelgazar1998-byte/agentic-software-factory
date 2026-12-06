# SOLUTION — the saved exercise solution

Every deliverable in `s04/` was produced by really running the commands against this repo — the outputs pasted in the files are the actual script outputs, not retyped numbers.

## What was run (from the repo root)

| Mission | Command | Result |
|---|---|---|
| 1 | the wiring-count script over `factory/models.conf` + `factory/skills/*/SKILL.md` | roles with a command: 4 · distinct commands: 3 · skill files: 5 · production lines: 4 · Acceptance: 2 / Accept: 3 → `s04/t01-wiring.md` |
| 2 | `cp -R factory/skills/_template .../s04/month-close` + filling the SKILL.md by hand | the hired `month-close` line (finance) → `s04/month-close/SKILL.md` + `s04/t02-new-line.md` |
| 3 | `checks/check_old_refs.py` + `check_claims.py` + `check_numbers.py` on `tests/fixtures/good_report.md` and `bad_report.md`, twice, plus `check_numbers.py --company`; the acceptance-owner count | good = exit 0 every time, bad = exit 1, company = exit 1 (planted trap); offer-page: auto: 6, reviewer: 4 → `s04/t03-two-spaces.md` |
| 4 | the index-count script + `python3 mcp/test_company_door.py` + the door `tool_get_file` on the cancelled May price list | files: 24 · current: 21 · old: 3 · 11 tests OK · the verbatim `status=old` refusal → `s04/t04-memory.md` |
| 5 | the diff/count script over `acceptance.before.md` → `acceptance.md` + the `CHANGE.md` Rejected line | before: 10 · after: 10 · changed lines: 2 · item 5 · headline numbers · Rejected line: 5 → `s04/t05-skillify.md` |
| 6 | the item-count script over the four acceptance files + writing 4 own pass-fail checks | offer-page: 10 · weekly-report: 11 · partner-first-message: 12 · return-decision: 13 → `s04/t06-evals.md` |

## Verify it yourself

```
python3 sessions/04-context-memory-skills/check_s04.py sessions/04-context-memory-skills/SOLUTION/s04
```

All six missions print PASS. On an empty or missing folder the script exits 1.
