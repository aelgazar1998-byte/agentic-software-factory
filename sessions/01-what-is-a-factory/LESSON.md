# Session 01 — what an AI-run factory means, and why most of them fail

The full lesson text: your course page for session 01 (study notes + script). The hands-on exercise: `EXERCISE.md`. The chart: `flow.svg`.

The six ideas, each with its place in the repo:

1. **Outcome before output** — output got cheap, and the money is in the outcome. In the repo: `checks/check_numbers.py` — numbers are computed from the files, not from memory.
2. **The factory runs on its own work** — automate the whole chain, not just the writing step. In the repo: `factory/commands/run-line.md` — brief, analyst, writer, check, review, gate.
3. **One gate for context** — one door to the company data, and any old file is refused with the reason. In the repo: `mcp/company_door.py`.
4. **Who says the work is done** — an acceptance sheet written before the work, and an independent reviewer who did not write it. In the repo: `factory/agents/reviewer.md`.
5. **Reading has a ceiling** — what can be checked by rule gets checked automatically, and what needs judgment or money reaches a human. In the repo: `factory/commands/gate.md`.
6. **Pay for the difficulty** — a difficulty ranking, the cheapest executor that is enough, and the expensive work always goes to the strongest. In the repo: `factory/agents/routing.md`.

The measured comparison (one-chat versus separate roles, all numbers from the logs): `../../RESULTS.md`.
