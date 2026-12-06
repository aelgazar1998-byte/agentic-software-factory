# t06 — budget, not token

The five roles and their `tools:` lines, verbatim from `factory/agents/*.md`:

| Role | tools: line (verbatim) |
|---|---|
| analyst | `tools: Read, Bash` |
| brief-check | `tools: Read, Bash` |
| reviewer | `tools: Read, Bash` |
| tester | `tools: Read, Bash` |
| writer | `tools: Read, Write, Edit, Bash` |

What kind of switch a tools list is: boolean — per verb, yes or no, the same on every call.

The writer's limits rewritten as the four budget dimensions (each with repo evidence):

| Dimension | The writer's budget | Evidence |
|---|---|---|
| how much | writes only from numbers.md + acceptance.md — no number of its own | `factory/agents/writer.md` must-never: a number not in numbers.md |
| how fast | at most 3 rounds | `runs/2026-12-03-offer-page-1/brief.md`: "(at most 3 rounds)" |
| what it can undo alone | its own edits inside the run folder — nothing outside it | the writer gets brief + numbers + acceptance, never the company files |
| who watches | the reviewer (independent), the tester (re-runs), and log.jsonl with sha256 on every handoff | `factory/ROLES.md` + the run's log.jsonl |

The sentence: a scope list cannot say how much, how fast, what is undoable, and who watches — that is a budget, not a token.
