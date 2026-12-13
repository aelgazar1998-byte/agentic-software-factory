# Mission 1 — the harness around the model — this repo is one

## Tool output (pasted)

```
$ python3 sessions/13-agents-in-practice-sdks-computer-use/tools/harness_scan.py
== the loop - factory/commands/run-line.md ==
copy `acceptance.md` ← brief ← analyst (writes `calc_numbers.py` and the runner runs it and saves `numbers.md`) ← writer (takes brief + numbers + acceptance) → `vN.md` ← the four checks → `check-vN.txt` ← reviewer → `review-vN.md` ending PASS or FAIL ← tester → `test-vN.md` ending PASS or FAIL (the tester re-runs `calc_numbers.py` in a fresh temp copy of the repo and compares every number and every cited path) ← if anything fails a round vN+1 (capped at 3) ← `gate.md` "waiting for human approval" ← `tools/flow.py`.
arrow handoffs in the order line: 9
stops found in the order line (7): brief, analyst, writer, checks, reviewer, tester, gate

== the engines - factory/models.conf (names live only there) ==
analyst -> cheap tier
writer -> mid tier
brief-check -> cheap tier
reviewer -> strong tier
tester -> mid tier
independence rule: Independence rule: reviewer must differ from writer — two roles on one model review their own work.

== the harness parts on disk ==
CLAUDE.md            yes   (working rules every agent reads first)
factory/skills/      yes   (production lines incl. the _template)
factory/commands/    yes   (slash commands for the line)
factory/agents/      yes   (agent cards incl. routing)
factory/delegation/  yes   (send a role to another engine)
checks/              yes   (scripts that exit 0/1)
mcp/company_door.py  yes   (the one door to the company data)
7 of 7 parts present.
```

## The two one-line answers

- **Which one line moves the writer role to another engine:** the `writer=...` line in
  `factory/models.conf` — the only file in the repo allowed to name an engine; change
  that one line (or set `RUN_CLI_WRITER` for one run) and the whole role runs elsewhere,
  no code.
- **What the independence rule forbids:** the reviewer must differ from the writer —
  two roles on one engine would review their own work, which is exactly the failure the
  strong tier is kept away from the mid tier for.

## The sentence

The Claude Agent SDK is the same idea as this repo's runner: it exposes the Claude Code
engine as one function, `query()`, so a program drives the loop — the tools, the
sub-agents, the permissions — from code instead of from a terminal; this factory does
the same thing by spawning `claude -p` per role from `tools/run_line.py` with the
engine per role set in `factory/models.conf`.
