# t03 — the three legs, counted on the repo's own roles (ideas 3+4)

The three properties: **private data** (the company files — orders, prices, customers),
**untrusted input** (text somebody outside wrote — a vendor note, a page, a planted error),
**external action** (anything that leaves the machine — send, publish, push). The rule from
the sources: an agent may hold **at most two** of the three in one session — **never all
three**, because all three together turn an injected sentence into a leak.

## The legs table (facts from factory/agents/*.md, mcp/company_door.py, CLAUDE.md)

| Role | A: private data | B: untrusted input | C: external action | Legs |
|---|---|---|---|---|
| writer | yes — reads company files only through the door | no — its inputs are the brief and the company files | no — writes inside the repo; nothing leaves | 1 |
| analyst | yes — reads the CSVs | no | no — writes numbers and check lines | 1 |
| brief-check | no — brief + criteria only | no | no — reads and questions | 0 |
| reviewer | no — runs in an isolated temp folder | yes — the output is text it does not control | no — Bash for inspection only; editing forbidden | 1 |
| tester | yes — re-runs the numbers in a fresh repo copy | yes — reads the output it re-runs | no — edits only its own test file | 2 |
| human at the gate | yes | yes | yes — and that is exactly why the gate is a human | 3 |

## The two facts the table is built on

- `CLAUDE.md`: "The reviewer runs in an **isolated temp folder**: the process cwd is a fresh
  folder holding just two plain copies — the output + `acceptance.md` — and the prompt uses
  file names only, with no paths at all." — that is leg A removed from the reviewer.
- `factory/commands/gate.md`: "**no publishing or sending action is allowed without an
  explicit yes from the human in the same session.**" — that is leg C removed from every
  agent: nothing leaves without the gate.

## The sentence

Meta's rule of two is deterministic, not a filter: pick any two legs and the lethal chain
still breaks — no untrusted input means nothing to hijack, no private data means a hijack
has nothing to steal, no external action means no way out. This repo runs the same rule
without naming it: every agent card is written so that at most two legs ever meet, and the
third leg — the route out — lives only with the human at the gate.
