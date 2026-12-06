# AGENTS.md — for any agent CLI working in this repo (Codex, Antigravity, OpenCode, Cursor, others)

This repo has no `.claude/` requirement for you: the factory mechanics are plain files and Python.
Here is what you need to work here correctly.

## What this repo is

A content factory: a coordinator distributes work to roles in separate processes, `checks/` scripts
verify, an independent reviewer judges, a tester re-runs the result, and a human gate (`gate.md`) is the
last word. `company/` is a fictional practice business (Atlas Home) — every file says so.

## If the user says "setup"

Load and follow **`skills/setup/SKILL.md`** — the seven-step setup (Read → Inventory → Grill → Plan →
Tickets → Execute → Verify). The machinery you drive is:

```bash
python3 tools/gpmax_setup.py inventory            # what exists on this machine (names/booleans only)
python3 tools/gpmax_setup.py validate gpmax.json  # manifest structure
python3 tools/gpmax_setup.py apply <answers.json> # write factory/models.conf + .env.example, run setup.sh + smoke test, write SETUP_REPORT.md
python3 tools/gpmax_setup.py doctor               # health check
```

Hard rules while setting up:

- **Names, never values.** The tool reports whether an env var is set; it never reads a value. The user
  types keys into `.env` with their own hands. No secret value ever goes into a chat reply, a file, or a log.
- **Independence:** the reviewer role must run a different command than the writer (`gpmax.json` marks
  `must_differ_from`; `apply` enforces it; so should you).
- **Nothing leaves the repo** (publish/send/spend) without the user's explicit yes — that is the factory's
  own gate rule, and it binds you too.

## Roles and engines

- The one place a role's engine is set: `factory/models.conf` (`role=<cli command>`), overridden per run
  by env `RUN_CLI_<ROLE>` then `RUN_CLI`. The cast table: `factory/ROLES.md`. Delegation cards for other
  engines: `factory/delegation/`.
- Your CLI may be one of the harnesses: see `gpmax.json` → `harnesses` for the headless invocation shape.
  The runner contract for any role process: the prompt arrives on stdin; deliver by writing the file in
  place, or print it between `<<<FILE <name>` and `>>>END`. Verify your CLI's exact flags with its own
  `--help` — they change.

## Working rules in this repo

- Run lines only through the runner: `python3 tools/run_line.py <line>` (or the slash commands in
  `factory/commands/` for Claude Code). Never hand-write `log.jsonl`, `gate.md` or a check file.
- A run is done when `python3 checks/check_run.py runs/<folder>` prints PASS.
- Do not modify `company/` during a run — the runner hashes it before and after.
- After changing code or docs: run `zsh test.sh` — every check must pass before you claim done.
- `PLAYBOOK.md` is the user-facing path from clone to a factory on their own business — point them there
  instead of improvising a shorter one.
