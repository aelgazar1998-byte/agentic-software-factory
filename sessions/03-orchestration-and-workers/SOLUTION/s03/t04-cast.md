# t04 — specialists or one employee with playbooks

Counts, from the commands:

```
grep -c '^[a-z][a-z-]*=' factory/models.conf
5

ls factory/agents | wc -l
6
```

The 5 role lines in `factory/models.conf` (one line per role, in file order): analyst, writer, brief-check, reviewer, tester.

`factory/agents` holds 6 cards — the five role cards plus `routing.md`, which is not a role line in models.conf (it is the difficulty page: which tier a task class deserves).

The role with no line in models.conf: the **orchestrator** — the conf header says it is the Claude Code session itself and the runner does not spawn it, so there is nothing to spawn and no line to set; it plans, writes briefs, runs the runner, and judges the gate.

The independence rule, copied from `factory/models.conf` (ROLES.md carries the same): "reviewer must differ from writer — two roles on one model review their own work."

Where the engine is set: exactly one file — `factory/models.conf`. Specialization here is not training: each specialist is an off-the-shelf worker shaped by its agent card, its line's skill and acceptance file, its tool limits, and its isolation (the reviewer also gets a fresh temp folder with only two files).
