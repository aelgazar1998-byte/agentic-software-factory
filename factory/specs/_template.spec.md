# Spec: <line-name> — one page, agreed before any mission starts

Hilltop-style spec: the team agrees on this one page first, then the missions table
below is the only work that happens. When a mission finishes, its agent picks the next
mission whose dependency is satisfied. Copy this file to `factory/specs/<line-name>.spec.md`
and fill every cell with real files that exist in the repo.

## Goal

One sentence: what exists when this spec is done, and for whom.

## Why now

Two or three lines: the pressure that makes this worth doing now.

## Approved by

The human owner approves this page before mission 1 starts. No approval, no work.

| Name | Role | Date |
|---|---|---|
| <name> | human gate | YYYY-MM-DD |

## Acceptance

The written criteria, agreed before work starts and counted after work ends:
`factory/skills/<line-name>/acceptance.md`. A copy travels inside every run folder
(`runs/<run-id>/acceptance.md`) and the independent reviewer judges item by item
against that copy only.

## Missions in order

An agent picks the next mission whose "waits for" is done. The "check" column is the
exact command that decides "done": exit 0 is not enough, the pasted output line is
the evidence.

| # | mission | done by (agent file) | takes (input files) | hands over (output file) | waits for (dependency) | check (exact command) |
|---|---|---|---|---|---|---|
| 1 | write brief + acceptance copy into the run folder | factory/commands/run-line.md | factory/skills/<line-name>/SKILL.md | runs/<run-id>/brief.md | nothing | `test -f runs/<run-id>/brief.md && echo BRIEF_OK` |
| 2 | ... | factory/agents/analyst.md | ... | ... | 1 | `...` |

After filling the table: copy the repo (`cp -R business-factory "$TMPDIR/bfh"`), run
every check command from the copy root, and paste each command's real first output
line under the table:

1. `<first output line>`

## Gate

Who reviews before anything ships, and what blocks it:

- Independent reviewer (`factory/agents/reviewer.md`) judges the final output against
  the Acceptance copy only — verdict PASS or FAIL in `runs/<run-id>/review-vN.md`.
- Then the human owner decides at the gate (`factory/commands/gate.md`, recorded in
  `runs/<run-id>/gate.md`). Nothing leaves the company without an explicit yes.
- Blocks: any check exit != 0, any FAIL verdict, any failed automatic acceptance item,
  any modified `company/` file, or a missing human approval.

## Status

Read status from `runs/<run-id>/log.jsonl` — one JSON line per step, in order
(`who` / `to` / `what` / `why` / `result` / `seconds` / `attempts`):

- Last line has `"what": "check_run"` with `"result": "passed"` = the whole run is
  complete (`python3 checks/check_run.py runs/<run-id>` was the final word).
- Otherwise: the current mission is the first one whose handover file has no
  `sent`/`passed` line yet; every mission above it is done.
- A line with `"result": "waiting"` on `gate.md` = all missions done, waiting on the
  human.
- `"attempts"` greater than 1 = that mission was retried; `seconds` = measured wall
  time for that step.
