# Mission 2 — the hired employee: the month-close line

Command run (from the repo root):

```
cp -R factory/skills/_template sessions/04-context-memory-skills/SOLUTION/s04/month-close
```

(The template's `acceptance.md` is filled at run time — the hiring form I deliver is the `SKILL.md` itself.)

**The line name:** `month-close` — a finance line that produces a one-page month-close memo.

**The sections I filled in SKILL.md:** frontmatter `name:` · Goal · Inputs · Steps · Acceptance · Handoffs — every template placeholder removed.

- **Goal:** one line — the memo, every number recomputed from the files.
- **Inputs:** three real company files I opened first: `company/finance/month_close.csv`, `company/expenses.csv`, `company/policies.md`.
- **Steps:** 6 atomic steps — brief, analyst script, writer, the three checks, reviewer, gate.
- **Acceptance:** 4 countable items (recomputed numbers, verbatim status, no unindexed file, `check_run.py` PASS).

**The handoff chain (one line):** main ← analyst ← writer ← checks ← reviewer ← human gate (sending).
