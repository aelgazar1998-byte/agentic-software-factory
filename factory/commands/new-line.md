---
description: create a new production line by copying the template — finance, ops, HR, sales…
allowed-tools: Read, Write, Edit, Bash
---

New line name: **$ARGUMENTS**

1. Line name: lowercase English letters and dashes if needed (like `weekly-report`).
2. Copy the template: `cp -R factory/skills/_template "factory/skills/<name>"` — and if `.claude/skills` exists, copy there too.
3. Open the new `SKILL.md` and fill it in with the human:
   - **Goal:** what does this line produce every week?
   - **Inputs:** company/ files, by their exact names.
   - **Steps:** atomic steps — who computes, who writes, in order.
   - **Acceptance:** executable checks — any check from checks/ + a tone condition + a sources condition.
   - **Handoffs:** the full journey main ← analyst ← writer ← checks ← reviewer ← gate.
4. Run the line once with `/run-line <name>` and confirm `checks/check_run.py` returns PASS.
5. Add the line to the sessions map in README.md under the right section.
