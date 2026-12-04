---
description: run a full production line with the runner — every role in its own process, with mandatory run evidence
allowed-tools: Bash, Read
---

You are the **coordinator** in the Atlas Home factory. The output is not by your hand — you run the runner and read its result.

**The requested line:** `$ARGUMENTS`

## Running it
1. Run the runner from the factory root:
   `python3 tools/run_line.py <line>`
2. The runner is what enforces separation mechanically — **each role in its own process**, built from `RUN_CLI` (default `claude -p`, the prompt on stdin, and relative paths resolve from the factory root so it works from any cwd), a 900-second timeout per role, and exactly one retry only if it is genuine: non-zero exit or the output contains "API Error" or "rate limit" or "code 1302" — an ordinary number like 4290 in the reply is not a rate limit (on a real 429 we sleep 120 seconds before the retry).
3. The order the runner follows: copy `acceptance.md` ← brief ← analyst (writes `calc_numbers.py` and the runner runs it and saves `numbers.md`) ← writer (takes brief + numbers + acceptance) → `vN.md` ← the four checks → `check-vN.txt` ← reviewer → `review-vN.md` ending PASS or FAIL ← tester → `test-vN.md` ending PASS or FAIL (the tester re-runs `calc_numbers.py` in a fresh temp copy of the repo and compares every number and every cited path) ← if anything fails a round vN+1 (capped at 3) ← `gate.md` "waiting for human approval" ← `tools/flow.py`.
3b. **Which engine runs each role:** the command per role is resolved `RUN_CLI_<ROLE>` env (dash → underscore, upper case, e.g. `RUN_CLI_WRITER`) > `RUN_CLI` env > `factory/models.conf` (one line per role) > the built-in `claude -p`. The cast table with what each role is good at: `factory/ROLES.md`; sending a role to another engine: `factory/delegation/`.
4. **Reviewer isolation is real by folder:** the reviewer process's cwd is a new temporary folder holding only two copies — the output + `acceptance.md` — and the prompt carries only the file names. The verdict is read from there, moves into the run, and the folder is deleted. The known isolation limit: the process can open absolute paths if its tool rules allow — the real separation is that the prompt has no paths and the folder holds only two files.
5. **Round 2+ has no old file:** before every spawn the runner rotates `calc_numbers.py` and `numbers.md` to an `-rN` copy — whatever passes must be written in that very round.
6. Run folder: `runs/<today-date>-<line>-<number>` (the runner picks the lowest free number). Want a specific folder: `--out runs/<folder>`.
7. Every line in `log.jsonl` is written by the runner: who/to/what/why/result + **seconds measured by the runner itself + start/end in ISO timestamps + pid + exit_code + attempts + sha256 of the file**. Writing a log by hand is forbidden.

## After running
- Read the runner's last two lines: `check_run.py` must be PASS — if not PASS, the line is not done.
- Present to the human: the final version, the reviewer's verdict, and the gate — **nothing leaves without an explicit yes**.

## Strict rules
- Relative paths only. Model names live only in `factory/models.conf` and the agent frontmatter (`factory/ROLES.md` and `factory/delegation/` may quote those lines) — never anywhere else.
- Never modify any file in `company/`, and never use any file with status `old`.
- Running the line as one session or personas is forbidden — the runner is the separation.
