# Session 04 exercise — context, memory, skills

The full lesson: your course page for session 04 (study notes + script). Here are the repo missions only — a script scores them, not guesswork, and every number comes out of a real file in this repo. Deliverable files go in the `s04` folder next to the repo. Keep the exact printed lines shown in each Answer standard — the script looks for them.

## Mission 1 — idea 1: same engine, different wiring
**Inputs:** `factory/models.conf` and the five `factory/skills/*/SKILL.md` files.
**Do this:** in Claude Code ask: "Write a script that reads factory/models.conf and counts (1) the roles that have a command line, (2) the distinct commands, and reads every factory/skills/*/SKILL.md and counts the skill files, the production lines (every skill folder except _template), and how many files spell the acceptance section 'Acceptance' versus 'Accept' as a header. Run it and show me the output." Then write one sentence: what actually changes the job, if the engine lines are shared — the wiring (the inputs, the steps, the acceptance) or the engine.
**Deliverable:** `s04/t01-wiring.md`: the script output and the sentence.
**Answer standard:** the file holds the exact lines `roles with a command: 4`, `distinct commands: 3`, `skill files: 5`, `production lines: 4`, `Acceptance: 2`, `Accept: 3`, and the sentence says the engine is the same and the wiring is what changes the job.

## Mission 2 — idea 2: hire your own employee (a skill file)
**Inputs:** `factory/skills/_template/SKILL.md` and `factory/commands/new-line.md`.
**Do this:** do the steps of `/new-line` by hand, into your own folder: `cp -R factory/skills/_template s04/<your-line-name>` (lowercase English and dashes). Do not write inside `factory/`. Open the copied `SKILL.md` and fill it with the human in mind: a Goal in one line, Inputs that are real `company/` files (open them to be sure they exist), atomic Steps in order, countable Acceptance items, and the Handoffs chain from the coordinator to the human gate. Delete no section and leave no template placeholder (nothing that starts with `<`).
**Deliverable:** `s04/<your-line-name>/SKILL.md` (filled) and `s04/t02-new-line.md`: the line name, the sections you filled, and the handoff chain in one line.
**Answer standard:** the copied SKILL.md keeps the frontmatter `name:`, keeps the sections Goal, Inputs, Steps, Handoffs and the acceptance section (spelled `Acceptance` or `Accept`), holds zero template placeholders (`<line-name>`, `<the task verbatim>`, `<who must approve`, `<file.csv or md>` must all be gone), names only real `company/` files in Inputs, and its handoffs end at the human gate. The note `t02-new-line.md` mentions `SKILL.md` and the handoff chain.

## Mission 3 — idea 4: two places for the computing
**Inputs:** `tests/fixtures/good_report.md`, `tests/fixtures/bad_report.md`, the `checks/` scripts, and `factory/skills/offer-page/acceptance.md`.
**Do this:** (1) run each of `check_old_refs`, `check_claims`, `check_numbers` on the good report and on the bad report, and write the exit for each (`exit 0` or `exit 1`) — then run them again on the good report: same results. (2) run `python3 checks/check_numbers.py --company` and write its exit. (3) in Claude Code ask: "Write a script that counts the acceptance items of factory/skills/offer-page/acceptance.md by owner — the `[auto]` items and the `[reviewer]` items. Run it and show me the output." (4) write one sentence classifying which items are the deterministic space and which are the latent space, and why.
**Deliverable:** `s04/t03-two-spaces.md`.
**Answer standard:** the file holds `good_report.md` with `exit 0` and `bad_report.md` with `exit 1` for the three checks, the `--company` run with `exit 1` (the planted trap), the lines `auto: 6` and `reviewer: 4`, and the sentence says the `[auto]` items are the deterministic space (same answer every run) and the `[reviewer]` items are the latent space (judgment).

## Mission 4 — idea 5: the company brain needs pruning
**Inputs:** `company/index.json`, `mcp/test_company_door.py`, and the door `mcp/company_door.py`.
**Do this:** in Claude Code ask: "Write a script that reads company/index.json and prints the number of files, the count of each status, and the path of every file with status old. Run it and show me the output." (2) run `python3 mcp/test_company_door.py` and write how many tests ran. (3) ask the door for the cancelled May price list: `python3 -c "import sys; sys.path.insert(0,'mcp'); import company_door as d; print(d.tool_get_file({'path':'prices/prices_us_2026-05.csv'})['content'][0]['text'])"` — and copy the refusal verbatim. (4) write one sentence: why search without pruning is dangerous, and what makes this memory trustworthy.
**Deliverable:** `s04/t04-memory.md`.
**Answer standard:** the file holds `files: 24`, `current: 21`, `old: 3`, the three old paths exactly (`prices/prices_us_2026-05.csv`, `pages/offer-fryer-2026-10.md`, `support/claim-cl-0914.md`), the door test line `11 tests`, the verbatim refusal containing `status=old`, and the sentence says search serves old facts with confidence, while owner + updated + status (provenance) is what makes the memory trustworthy.

## Mission 5 — idea 6: never a one-off — skillify
**Inputs:** `factory/skills/offer-page/CHANGE.md`, `factory/skills/offer-page/acceptance.before.md`, `factory/skills/offer-page/acceptance.md`.
**Do this:** in Claude Code ask: "Write a script that counts the numbered acceptance items in acceptance.before.md and in acceptance.md, counts the changed lines between the two files, and counts how many run folders the Rejected line of CHANGE.md cites. Run it and show me the output." Then read the changed line in acceptance.md and write: which item changed, what rule it added, and one sentence: where does a rejection have to end so the next run inherits the fix?
**Deliverable:** `s04/t05-skillify.md`.
**Answer standard:** the file holds `before: 10`, `after: 10`, `changed lines: 2`, `item 5`, `headline numbers`, the mention of `acceptance.before.md` and `CHANGE.md`, the line `Rejected line: 5`, and the sentence says the rejection ends in the skill file (the acceptance item), not only in the chat — the next runs inherit the fix.

## Mission 6 — idea 14: pass-fail evals you can count
**Inputs:** the four acceptance files: `factory/skills/offer-page/acceptance.md`, `weekly-report`, `partner-first-message`, `return-decision`.
**Do this:** in Claude Code ask: "Write a script that prints, for every factory/skills/*/acceptance.md except _template, the line name and the number of numbered items, in the format `line-name: N items`. Run it and show me the output." Then write your own evals for the line you hired in Mission 2: a section `## My pass-fail checks` with at least 3 checks, each one line starting with `- PASS if` and ending with a fact a script or a reader can decide with one look — no scores out of 5, no "is it good?".
**Deliverable:** `s04/t06-evals.md`.
**Answer standard:** the file holds the four lines `offer-page: 10 items`, `weekly-report: 11 items`, `partner-first-message: 12 items`, `return-decision: 13 items`, and the section `## My pass-fail checks` with at least 3 lines starting `- PASS if`, each about your own line from Mission 2.

## Commands used from the repo
`/new-line` steps by hand (Mission 2, into your `s04/` folder) · `checks/*.py` on the fixtures (Mission 3) · `mcp/test_company_door.py` + the door (Mission 4). Missions 1, 5 and 6 need no command: ask for a script and read its output.

## Before you deliver
- Every mission has one file with the name written above (Mission 2 also has its hired line folder).
- Every number in the repo comes out of a script you ran, not from your head.
- No scores and no "looks good" — pass-fail only.
