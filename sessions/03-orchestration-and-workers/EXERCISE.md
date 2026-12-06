# Session 03 exercise — orchestration and workers, repo missions

The full lesson text: your course page for session 03 (study notes + script). Here are the repo missions only — a script scores them, not guesswork, and every number comes out of a repo file or a command you ran. Deliverable files go in the `s03` folder next to the repo. You need no live run: every mission works on the saved evidence already in `runs/` (or on your own run folder if you ran `/run-line weekly-report`).

## Mission 1 — idea 1: the loop is a control system
**Inputs:** `factory/skills/weekly-report/acceptance.md`, `factory/commands/run-line.md`, `checks/check_numbers.py`, `checks/check_claims.py`, `factory/agents/writer.md`.
**Do this:** (1) count the numbered acceptance items: `grep -c '^[0-9]*\. ' factory/skills/weekly-report/acceptance.md`. (2) in `run-line.md`, find the one script the coordinator runs to move the loop, and the file the coordinator hands the writer before any work. (3) write the four-row mapping table — set point / sensor / controller / actuator — and next to each, the repo part that plays it with its path: the set point is the acceptance file, the sensor is the checks (name at least the two above), the controller is the coordinator running the runner script, the actuator is the writer card.
**Deliverable:** `s03/t01-control-loop.md`: the mapping table + the item count with the command you ran.
**Answer standard:** the four words "set point", "sensor", "controller", "actuator" all appear. The set point row names `acceptance.md`. The sensor row names `check_numbers.py` and `check_claims.py`. The controller row names `tools/run_line.py`. The actuator row names `factory/agents/writer.md`. The acceptance item count is 11.

## Mission 2 — idea 2: the loop runs on files
**Inputs:** the saved run folder `runs/2026-12-03-weekly-report-1` — no need to run anything.
**Do this:** (1) `ls runs/2026-12-03-weekly-report-1 | wc -l` — the number of files in the folder. (2) `wc -l < runs/2026-12-03-weekly-report-1/log.jsonl` — the number of log lines. (3) write the chain of files in the order each step writes it, from `brief.md` to `gate.md` (six files, in order). (4) one sentence: what the feedback file `numbers.md` carries and which worker reads it.
**Deliverable:** `s03/t02-workflow-files.md`: the two counts with the commands, the file chain, and the sentence.
**Answer standard:** the folder name `runs/2026-12-03-weekly-report-1` appears. The chain holds all six names in order: `brief.md`, `numbers.md`, `v1.md`, `check-v1.txt`, `review-v1.md`, `gate.md`. The folder holds 12 files. The log holds 12 lines. The sentence says the writer builds `v1.md` from `numbers.md` only (or: the writer reads `numbers.md`).

## Mission 3 — idea 3: output is untrusted input
**Inputs:** `tests/fixtures/good_report.md`, `tests/fixtures/bad_report.md`, and three checks: `checks/check_old_refs.py`, `checks/check_claims.py`, `checks/check_numbers.py`.
**Do this:** run each check on each file (`python3 checks/check_old_refs.py tests/fixtures/good_report.md` and so on, six runs), and record the exit code of every run (`echo $?`). Copy one rejection line verbatim from any bad-report run — copy it, do not rephrase it. Then one sentence: when does agent output become trusted input?
**Deliverable:** `s03/t03-untrusted-output.md`: the six-run table (check × file × exit code), the verbatim line, the sentence.
**Answer standard:** the good report passes all three checks (exit 0 each). The bad report is rejected by all three (exit 1 each). One verbatim line containing "recompute gave 1806200", or "cites an old file", or "claim without a source". The sentence says the output is trusted only after the checks pass (or: only after the checks pass does it enter the record).

## Mission 4 — idea 4: specialists or one employee with playbooks
**Inputs:** `factory/models.conf`, `factory/ROLES.md`, and `ls factory/agents`.
**Do this:** (1) count the role lines: `grep -c '^[a-z][a-z-]*=' factory/models.conf`, and list the role names. (2) `ls factory/agents | wc -l` — and name the one card that is not a role line in models.conf. (3) write which role has no line in models.conf, and why (read the conf header: it is not spawned by the runner). (4) copy the independence rule from the conf or from ROLES.md — the rule about the reviewer and the writer. No engine names are needed anywhere in your file: the point is who the workers are and where their engine is set.
**Deliverable:** `s03/t04-cast.md`: the role list with the count, the non-role card, the no-line role with the reason, the rule sentence.
**Answer standard:** the five roles analyst, writer, brief-check, reviewer, tester all appear. The card `routing.md` is named as the one that is not a role. The orchestrator is the role with no line (it is the session itself, not spawned). The rule sentence says the reviewer must differ from the writer (or: must be different / not the same engine). The counts 5 and 6 both appear.

## Mission 5 — idea 5: one loop, named owners
**Inputs:** `runs/2026-12-03-weekly-report-1/log.jsonl`.
**Do this:** (1) build the handoff table: every log line whose `to` is not `log` is a real handoff — list them (line number, who → to, what). Count the handoffs and count the total log lines. (2) list the distinct `who` values. (3) two answers with line numbers as proof: does the analyst finish before the writer starts? does any real handoff come after the gate handoff (`coordinator` → `human`)?
**Deliverable:** `s03/t05-handoffs.md`: the table, the two counts, the who list, the two order answers.
**Answer standard:** 8 handoffs out of 12 log lines. The four who values coordinator, analyst, writer, reviewer all appear. The order proof: the analyst finishes before the writer starts (or cites the log line numbers, e.g. line 5 before line 6). The gate handoff is `coordinator` → `human`, and after it only log entries come (no real work handoff).

## Mission 6 — idea 6: test before trust
**Inputs:** `checks/check_run.py`, the real run `runs/2026-12-03-weekly-report-1`, the scripted archive run `runs/archive-scripted/2026-12-03-offer-page-1`, and `zsh test.sh` at the repo root.
**Do this:** (1) `python3 checks/check_run.py runs/2026-12-03-weekly-report-1; echo $?` — record the exit code. (2) the same on the scripted archive run — record the exit code and copy verbatim the line that ends with "a run without evidence is not a run". (3) run `zsh test.sh` at the repo root (it takes a few minutes), record the exit code and copy the last line verbatim. (4) one sentence: why a log written by the executor itself is not evidence.
**Deliverable:** `s03/t06-test-before-trust.md`: the two exit codes, the two verbatim lines, the sentence.
**Answer standard:** exit 0 on the real run, exit 1 on the scripted one. The verbatim line contains "a run without evidence is not a run". test.sh exits 0 and the last line reads "every check passed and the real runs are present — the factory is ready." The sentence says the writer of the log can write whatever it wants (or: only the runner writes the log, so a self-written log proves nothing).

## Commands used from the repo
All scoring evidence is plain commands: `grep -c`, `ls | wc -l`, `wc -l`, and the python checks above. In Claude Code you can also run `/check` on a run folder (it runs the same checks — mission 6, step 1) and read the `gate.md` that `/gate` produces (mission 2, last file in the chain). Missions 1, 4 and 5 need no slash command: read files, run the counting commands.

## Before you deliver
- Every mission has one file with the name written above, in your `s03` folder.
- Every number in your files comes out of a command you ran, not from your head.
- Score yourself: `python3 sessions/03-orchestration-and-workers/check_s03.py <your s03 folder>` — PASS on all six, or fix and rerun.
