# Session 03 — orchestration and workers

The full lesson text: your course page for session 03 (study notes + script). The hands-on exercise: `EXERCISE.md`.

One line: a factory is not one smart chat — it is a **controlled loop with named workers**: a set point, a sensor, a controller, an actuator, and a log that proves the order.

The six ideas, each with its place in the repo:

1. **The loop is a control system** — the set point is `acceptance.md`, the sensor is `checks/`, the controller is the coordinator running `tools/run_line.py`, the actuator is `factory/agents/writer.md`.
2. **The loop runs on files** — every step reads only the file the last step wrote: `brief.md` → `numbers.md` → `v1.md` → `check-v1.txt` → `review-v1.md` → `gate.md` (in any run folder under `runs/`).
3. **Output is untrusted input** — agent output enters the record only through the checks (`checks/check_*.py`), never straight from the agent's word.
4. **Specialists or one employee with playbooks** — the cast: `factory/ROLES.md` + `factory/models.conf` (5 roles, one line each; specialization is files and isolation, nothing is fine-tuned).
5. **One loop, named owners** — every handoff has a `who` and a `to`; `log.jsonl` in a run folder is the proof of who did what, in what order.
6. **Test before trust** — "done" is an exit code, not a feeling: `checks/check_run.py` on the run folder, and `zsh test.sh` for the whole factory.

The missions: `EXERCISE.md` — six missions on the real repo files, deliverables in `s03/`, scored by a script, not guesswork.

The one command to start: open Claude Code in the repo folder and run `/run-line weekly-report` — then work the missions against the run folder it creates (or against the saved run `runs/2026-12-03-weekly-report-1`).
