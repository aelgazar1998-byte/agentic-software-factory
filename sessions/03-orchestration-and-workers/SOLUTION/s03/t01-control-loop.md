# t01 — the loop is a control system

Item count command and result:

```
grep -c '^[0-9]*\. ' factory/skills/weekly-report/acceptance.md
11
```

The mapping table (control part → repo part that plays it):

| Control part | Repo part | Path | What it does in the loop |
|---|---|---|---|
| set point | the acceptance criteria of the line | `factory/skills/weekly-report/acceptance.md` | the target state written before the work — 11 numbered items, each with one owner ([auto] or [reviewer]) |
| sensor | the automated checks | `checks/check_numbers.py`, `checks/check_claims.py` (the line runs four: also `check_old_refs.py` and `check_policy.py`) | they measure the output against the set point — recompute numbers, catch claims without a source — and exit 0/1 |
| controller | the coordinator running the runner | `tools/run_line.py` (the command page: `factory/commands/run-line.md`) | reads the sensor verdicts and steers: PASS → next step, FAIL → a new round back to the actuator (capped at 3) |
| actuator | the writer | `factory/agents/writer.md` | the worker that changes the world — writes `v1.md` from `numbers.md` + `acceptance.md` |

One line on the loop: the controller (`run_line.py`) compares what the sensor (`checks/`) measured against the set point (`acceptance.md`) and corrects the actuator (the writer) until the measurement matches the target — exactly a control loop, with files instead of wires.
