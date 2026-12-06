# SOLUTION — session 03: orchestration and workers

How this solution was produced: every deliverable in `s03/` comes from commands actually run against the repo — nothing is hand-invented. Run from the repo root (`business-factory/`).

## Commands run, in order, and what each produced

**Mission 1 (t01)** — `grep -c '^[0-9]*\. ' factory/skills/weekly-report/acceptance.md` → `11` (the acceptance items). The mapping rows came from reading `factory/commands/run-line.md` (the coordinator runs `tools/run_line.py`), the conf header in `factory/models.conf`, and the cards `factory/agents/writer.md`, `checks/check_numbers.py`, `checks/check_claims.py`.

**Mission 2 (t02)** — `ls runs/2026-12-03-weekly-report-1 | wc -l` → `12`; `wc -l < runs/2026-12-03-weekly-report-1/log.jsonl` → `12`. The six-file chain is the `ls` listing reordered by the steps in `factory/skills/weekly-report/SKILL.md`.

**Mission 3 (t03)** — six runs of the checks on the two fixtures:

```
python3 checks/check_old_refs.py tests/fixtures/good_report.md; echo $?   # 0
python3 checks/check_old_refs.py tests/fixtures/bad_report.md;  echo $?   # 1
python3 checks/check_claims.py  tests/fixtures/good_report.md;  echo $?   # 0
python3 checks/check_claims.py  tests/fixtures/bad_report.md;   echo $?   # 1
python3 checks/check_numbers.py tests/fixtures/good_report.md;  echo $?   # 0
python3 checks/check_numbers.py tests/fixtures/bad_report.md;   echo $?   # 1
```

The verbatim rejection line is copied from the last run's output: `recompute gave 1806200`.

**Mission 4 (t04)** — `grep -c '^[a-z][a-z-]*=' factory/models.conf` → `5`; `ls factory/agents | wc -l` → `6`; `ls factory/agents` names the sixth card `routing.md`. The independence rule is quoted from the conf header; the orchestrator's "no line" reason is the conf header too.

**Mission 5 (t05)** — parsed `runs/2026-12-03-weekly-report-1/log.jsonl` line by line (each line is JSON: who/to/what). 12 lines total; the 8 lines with `to` other than `log` are the handoff table; the distinct `who` values are coordinator, analyst, writer, reviewer; the gate handoff is line 10 (coordinator → human), and lines 11–12 go to the log only.

**Mission 6 (t06)** —

```
python3 checks/check_run.py runs/2026-12-03-weekly-report-1; echo $?                        # 0
python3 checks/check_run.py runs/archive-scripted/2026-12-03-offer-page-1; echo $?          # 1
zsh test.sh                                                                                # exit 0
```

The scripted run's verbatim line: `a run without evidence is not a run`. The test.sh last line, verbatim: `every check passed and the real runs are present — the factory is ready.`

## Scoring

`python3 sessions/03-orchestration-and-workers/check_s03.py sessions/03-orchestration-and-workers/SOLUTION/s03` → PASS on all six missions, exit 0.
