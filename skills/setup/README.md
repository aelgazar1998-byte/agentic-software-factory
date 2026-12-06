# skills/setup — the setup skill

Say **"setup"** to your main agent (any harness) inside this repo. The agent loads `SKILL.md` and walks
you from a fresh clone to a verified working factory on your own tools.

- `SKILL.md` — the seven steps: Read the manifest → Inventory your machine → Grill (one question at a
  time, recommended answer first) → Plan (`SETUP_PLAN.md`) → Tickets (each with an ACCEPT command) →
  Execute (`tools/gpmax_setup.py apply`) → Verify (smoke test + `SETUP_REPORT.md`).
- `examples/answers.example.json` — the shape of the answers file the Grill produces; also the input the
  acceptance test applies against a clean copy of the repo.
- `../tools/gpmax_setup.py` (repo root: `tools/`) — the machinery: `inventory` · `validate` · `apply` ·
  `doctor`. Names and booleans only — it never reads or writes a secret value; you type keys into `.env`
  yourself.

Install for another harness: Claude Code → `cp -R skills/setup ~/.claude/skills/setup`; Codex/Antigravity
→ they read `AGENTS.md` at the repo root.
