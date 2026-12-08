# Mission 4 — examples and prompt structure on a real skill

## 1. The 10 layers mapped onto `factory/skills/weekly-report/SKILL.md` (32 lines)

| Layer | In SKILL.md | Lines |
|---|---|---|
| 1. Task context | `## Goal` + the frontmatter `line:` | 2-3, 8-9 |
| 2. Tone context | absent | — |
| 3. Background data | `## Inputs` (orders.csv, expenses.csv, month_close.csv, campaigns.csv) | 11-15 |
| 4. Detailed rules | `## Steps` + `## Accept` | 17-29 |
| 5. Examples | absent — `grep -ci example` returns 0 | — |
| 6. Conversation history | absent (a skill file, not a chat) | — |
| 7. Immediate request | `## Steps` order (analyst first, writer second) | 18-20 |
| 8. Think step by step | absent as an instruction; enforced instead by step order (numbers before prose) | — |
| 9. Output format | `## Accept` (every number with a `check:` line, markets never mixed) | 25-29 |
| 10. Prefilled response | absent | — |
| — Final reminder | absent (nothing repeats the never-mix rule at the end) | — |

The skill is strong on context, data and rules, and has no examples and no final reminder — exactly the two layers this session says are cheap to add and high impact.

## 2. The grep

```
grep -ci example factory/skills/weekly-report/SKILL.md
0
```

## 3. The two added blocks (in `s11/weekly-report-annotated.md`)

- **One example block:** one correct `check:` line copied verbatim from the real run — `check: finance/month_close.csv 2026-10 revenue_us_usd=25841020` (from `runs/2026-12-03-weekly-report-1/numbers.md`, line 18) with the number formatted as the writer would print it: `revenue_us_usd = 25,841,020`.
- **One final reminder:** "Return exactly the structure above: every number with its `check:` line, US and UK each in its own line — never mix markets. If a number has no check line, do not ship it." — the most important instruction, repeated at the end.

## 4. The diff

```
diff factory/skills/weekly-report/SKILL.md s11/weekly-report-annotated.md
32a33,41
>
> ## Example (added in session 11, mission 4)
> One correct `check:` line under one number, the shape to copy:
>
>     revenue_us_usd = 25,841,020
>     check: finance/month_close.csv 2026-10 revenue_us_usd=25841020
>
> ## Final reminder (added in session 11, mission 4)
> Return exactly the structure above: every number with its `check:` line, US and UK each in its own line — never mix markets. If a number has no check line, do not ship it.
```

Nine lines added after line 32 (the copy is now 41 lines) — the example gives the writer a concrete template to replicate, and the reminder re-anchors the rule the checks enforce.
