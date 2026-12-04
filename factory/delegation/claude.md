# Delegation: Claude Code CLI — the default engine

This is what `factory/models.conf` already does — nothing to set up. The runner spawns each role as `claude -p`, prompt on stdin, working folder set per role (reviewer: a two-file temp folder; tester: a temp copy of the repo).

## The lines (verbatim from factory/models.conf)

```
analyst=claude -p --model haiku
writer=claude -p --model sonnet
brief-check=claude -p --model haiku
reviewer=claude -p --model opus
tester=claude -p --model sonnet
```

The orchestrator is the session itself — pick it with `/model`; it is not in models.conf.

## When to use it

Default. The CLI reads the logged-in session (no key lives in this repo, and none may). Tiers map to the roles honestly: haiku for mechanical number-crunching and brief checks, sonnet for prose and the applied run, opus for the independent judgment.

## Override without editing the file

```bash
RUN_CLI_WRITER="claude -p --model opus" python3 tools/run_line.py weekly-report   # one role, one run
RUN_CLI="claude -p --model haiku" python3 tools/run_line.py offer-page            # every role at once
```

## Cost note (USD)

On a Claude subscription plan (Max): included in the plan's rate limits — no per-call charge. On API keys: list prices at time of writing ≈ haiku $1 / sonnet $3 / opus $15 per million input tokens (output 5×/5×/75× respectively) — verify current prices before budgeting; a full line spends 3–6 role calls of a few thousand tokens each.
