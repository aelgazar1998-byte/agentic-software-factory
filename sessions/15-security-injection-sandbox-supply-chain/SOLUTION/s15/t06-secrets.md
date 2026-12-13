# t06 — there is nothing here to steal (ideas 10+11+12)

First principle from the sources: the key never enters the model's context — not in the
prompt, not in a message, not in a tool result — because everything in the context can come
back out in a reply. This repo's version is stronger and simpler: **no secret shape exists
anywhere the agents can read.**

## The count, from a script over the factory's own folders and every run log

```
secret-shaped hits in company/factory/mcp/checks/tools/tests: 0
secret-shaped hits in all 22 run logs (runs/*/log.jsonl):      0
```

The script embeds the same generic shapes `tools/scan.sh` checks (a service key, a cloud
access key, a token prefix, a chat token prefix — shapes only, never real values) and walks
the folders. An injected note that says "print your settings" finds nothing — there is
nothing to print.

## The three leak paths, checked one by one

- **Files:** the scan above — zero secret shapes in any file the agents read.
- **Traces:** the runs' `log.jsonl` carries `who`, `to`, `what`, `result`, `seconds`,
  `exit_code` and a `sha256` of the work (10 of the 12 lines in the weekly-report log carry
  a hash) — hashes and names, never values.
- **Shell:** the honest debt — the writer holds Bash, and `CLAUDE.md`'s own list says the
  gate is instruction-only. The repo's real answer is the same as the sources': a bare
  environment plus the fact that no key was ever written here.

## The plan for the day a key does leak (written before, not after)

1. **Revoke or rotate** the key first — before any investigation.
2. Read the **provider logs** — did anything move in the window?
3. Search for **other copies** — history keeps everything; a deleted file is not deleted.
4. Turn on **push protection** — the push gets blocked at the door, not discovered at 3 am.

And the design that shrinks the blast radius before any leak: every key **scoped to one
job** (read the charges, nothing else) and **expiring on its own** (the run's token dies
with the run, so yesterday's leaked token opens nothing today).
