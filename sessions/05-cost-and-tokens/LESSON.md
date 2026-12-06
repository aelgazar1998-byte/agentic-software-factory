# Session 05 — cost and tokens: what a run really bills you for

The full lesson text: your course page for session 05 (study notes + script). The hands-on exercise: `EXERCISE.md`.

The ideas, each with its place in the repo:

1. **Steps are the bill** — one call is cheap; the task became many steps, and every step is a new billed call. In the repo: `runs/2026-12-03-offer-page-1/log.jsonl` — a real run, line by line.
2. **Three drivers of a call** — input tokens, the cache share, and the turn count. In the repo: `sessions/05-cost-and-tokens/data/s05_calls.csv` (practice data).
3. **Limited or unlimited intelligence** — routine tasks stop gaining past a ceiling; judgment keeps gaining. In the repo: `factory/agents/routing.md` + `factory/models.conf` — the tiers and the one place a role's engine is set.
4. **The team wins and bills more** — the measured comparison. In the repo: `RESULTS.md`.
5. **The moving line breaks the cache** — anything that changes near the top makes the rest bill as new input. In the repo: `sessions/05-cost-and-tokens/data/s05_prompts.csv` (practice data).
6. **Trim once, at entry** — cut a big tool result one time when it enters; never re-edit stored messages. In the repo: `sessions/05-cost-and-tokens/data/s05_tool_result.txt` (practice data).
7. **Delegation multiplies the bill** — helpers bill about 15x the chat; count coordination before delegating. In the repo: `sessions/05-cost-and-tokens/data/s05_delegation.csv` (practice data).
8. **The brief is the whole world** — the helper bills tokens on whatever the brief makes it search for. In the repo: `runs/2026-12-03-offer-page-1/brief.md`.

The missions: 8 hands-on proofs, the mission number = the idea number — 1, 2, 4, 5, 9, 10, 16, 19 in `EXERCISE.md`. Every number is scored by a script.

One command to start: `python3 business-factory/sessions/05-cost-and-tokens/check_s05.py s05` — score at any moment; the missions and their inputs are in `EXERCISE.md`.
