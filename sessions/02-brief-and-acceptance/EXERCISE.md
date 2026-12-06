# Session 02 exercise — repo missions

The full lesson: your course page for session 02 (study notes + script). Here are the repo missions only — a script scores them, not guesswork. Every number in an answer standard comes out of the repo files (the factory of Atlas Home, a fictional training company) or out of a practice file under `data/` marked PRACTICE DATA - invented for training. Deliverable files go in the `s02` folder next to the repo.

## Mission 1 — idea 4: the spec that argues with itself
**Inputs:** `sessions/02-brief-and-acceptance/data/spec_practice_A.md`.
**Do this:** read the six rules. Two of them are each sensible on its own, but both cannot hold at the same time. Name the two rule numbers, quote the two words they disagree about, and write two sentences: what the executor would probably do if this spec was sent as-is, and which single sentence you would delete or rewrite to fix it.
**Deliverable:** `s02/m1-contradiction.md`: the rule pair, the disagreement, the two sentences.
**Answer standard:** the pair is R2 with R5. They disagree about "back order": R2 orders it automatically and R5 forbids it outright. Each one is sensible alone — the contradiction only appears when both are read together. An executor sent as-is has to guess one of the two, and the guess is silently wrong for whoever wrote the other rule. The fix is one rewritten sentence (for example R2 becomes: "when stock is missing, stop and ask the owner").

## Mission 2 — idea 6: conflict against gap, and the only oracle
**Inputs:** `sessions/02-brief-and-acceptance/data/spec_practice_B.md`.
**Do this:** (1) name the rule pair that conflicts (two rules about the same state that cannot both be true). (2) List every order state from the states line that no rule covers. (3) The tooling has three possible endings for what it finds: fix the wording, ask the user, or refuse that part. Write which ending the uncovered states need while the owner is away, and one sentence on who the only oracle for a spec is.
**Deliverable:** `s02/m2-gap.md`: the conflict pair, the uncovered states, the ending, the oracle sentence.
**Answer standard:** the conflict is R1 with R2 (paid: ships in 3 days versus a 5-day fraud hold). The uncovered states are packed, shipped and returned — six states on the states line, only three covered by rules. The ending for them is ask the user (wait for the owner): a missing rule is a decision, and the tool must not invent it. The only oracle for what the spec should say is the user — the owner of the decision.

## Mission 3 — idea 7: does this task need a spec?
**Inputs:** `sessions/02-brief-and-acceptance/data/tasks_practice.md`.
**Do this:** for each of the six tasks write "spec" or "no spec" and one line why: does the task leave an open decision the executor cannot resolve from the work itself, or not? Then write the one-line rule for what stays out of a spec.
**Deliverable:** `s02/m3-spec-or-not.md`: the six verdicts with reasons, and the rule.
**Answer standard:** T1, T4 and T6 need a spec: T1 leaves open the length cutoff and where the setting lives; T4 leaves open how a visitor counts as from the UK (a setting, a detector, or the account address); T6 leaves open whether the old address keeps receiving. T2, T3 and T5 need no spec: a careful person infers everything from the work itself. The rule: write in the spec only the decisions a careful person could not infer from the work itself.

## Mission 4 — idea 9: the five parts, on the real spec
**Inputs:** `factory/specs/weekly-report.spec.md`, `factory/skills/offer-page/task.md`, `RESULTS.md`.
**Do this:** (1) count the words of the spec with a script (`wc -w factory/specs/weekly-report.spec.md`). (2) The five parts of a short spec are: intent, acceptance criteria, one worked example, constraints, out of scope. For each part write where it lives in the real repo — as a section name, as a sentence, in another file, or missing. (3) The repo measured its own brief fix: from the section "Before / after the brief fix" in `RESULTS.md` count how many runs before the fix passed their first version, and how many after.
**Deliverable:** `s02/m4-five-parts.md`: the word count, the five-part map, the before/after counts.
**Answer standard:** the spec is 775 words. Intent = the "Goal" section. Acceptance criteria = the "Acceptance" section (it points at `factory/skills/weekly-report/acceptance.md`). One worked example = not in this spec; the offer-page line keeps its example in `factory/skills/offer-page/task.md` (the correct and the wrong headline). Constraints = a sentence, "without anyone editing any `company/` file", not a section. Out of scope = missing. Before the fix: 1 of 3 runs passed their first version; after: 3 of 3 (and rounds fell from 2 · 2 · 1 to 1 · 1 · 1) — a tiny sample, as the file itself warns.

## Mission 5 — idea 10: the rule in words, and WHEN / SHALL
**Inputs:** `factory/skills/offer-page/task.md` and `sessions/02-brief-and-acceptance/data/criteria_practice.md`.
**Do this:** (1) In `task.md` find the numbers rule and the example that rides with it, and copy the wrong headline verbatim with its reason. (2) Rewrite criteria C2 and C3 from the practice file in the WHEN / SHALL form: WHEN a condition, SHALL an observable behavior — each with a number in it.
**Deliverable:** `s02/m5-rules.md`: the quoted wrong headline with its reason, and the two WHEN / SHALL lines.
**Answer standard:** the wrong headline is "Atlas Digital Air Fryer 5 L" — the number 5 has no source and no check line in `company/`, so it is removed from the page. The rule is written in words first, the example only pins it down. The two rewrites each contain WHEN and SHALL with a number, for example: "WHEN the login page takes longer than 2,000 ms to answer, SHALL show a retry message" and "WHEN a form is submitted with an empty email field, SHALL show an error next to the field and send nothing".

## Mission 6 — idea 13 and idea 14: vague against verifiable
**Inputs:** `factory/skills/offer-page/acceptance.md` and `factory/skills/offer-page/acceptance.before.md`.
**Do this:** (1) Count the numbered items in `acceptance.md`, and how many of them are tagged [auto] (a script decides) and how many [reviewer] (a human judge decides from the output alone). (2) Diff `acceptance.before.md` against `acceptance.md` and copy the exact words item 5 gained. (3) Write which item is the one a human must judge because no rule can, and one sentence on where acceptance criteria live and when they are written.
**Deliverable:** `s02/m6-verifiable.md`: the counts, the gained words, the human item, the sentence.
**Answer standard:** 10 items: 6 tagged [auto] and 4 tagged [reviewer]. Item 5 gained: "headline numbers, the product line, and any written date, with no exceptions" — the vague "every number" became an enumerable condition, the same move as turning the adjective "fast" into a measured number. The human item is 6 (the tone: no exaggeration, no promise beyond policy) — a judgment call, not a rule. The criteria live inside the acceptance file written before the work, and a copy travels inside the run folder so the reviewer counts them after.

## Mission 7 — idea 11: the executor does not grade itself
**Inputs:** the four checks `checks/check_old_refs.py`, `checks/check_claims.py`, `checks/check_numbers.py`, `checks/check_policy.py`, and the two fixtures `tests/fixtures/good_report.md` and `tests/fixtures/bad_report.md`.
**Do this:** (1) Run each of the four checks on each fixture (`python3 checks/<check>.py tests/fixtures/<fixture>.md`) and record the exit code and one line of the reason. (2) Answer: who wrote the checks, when do they run (inside the writer's session or outside it), and why the bad report passing `check_policy` does not make it good. (3) One sentence: what a reviewer must see besides the changed lines.
**Deliverable:** `s02/m7-checks.md`: the 4 × 2 table of results, and the three answers.
**Answer standard:** on the good report all four exit 0. On the bad report: check_old_refs, check_claims and check_numbers exit 1 with printed reasons; check_policy exits 0 because the file holds no decision lines — each check covers one rule, a pass is never a verdict on the whole. The checks are separate scripts with exit codes, written before the work and run outside the writer's session — the executor cannot grade its own work. A reviewer must see the full repository (the recomputation comes from `company/`), not only the diff: judged without the repository, reviewers reject clean changes for problems that are not there.

## Mission 8 — idea 15: Given — When — Then
**Inputs:** `sessions/02-brief-and-acceptance/data/criteria_practice.md`.
**Do this:** rewrite C1 and C4 from the practice file in the Given — When — Then form: Given a fixed input, When one action happens, Then one observable result. Use the invented facts from the practice file so every line carries a number.
**Deliverable:** `s02/m8-gwt.md`: the two rewritten lines.
**Answer standard:** each line has Given, When and Then with a number from the practice file, for example: "Given the exact title of one of the 500 catalog products, When the learner searches for it, Then that product is the first of the 24 shown results" and "Given the month closed, When the report is opened, Then it lists exactly the 20 best sellers with a total that matches the sales file". A criterion without a ready check stays prose; in this shape it can be run.

## Commands used from the repo
Missions 1, 2, 3, 5, 8 need no factory command: read the practice files and ask for a script. Mission 4 uses `wc -w`. Mission 6 uses `diff` and a count. Mission 7 runs the checks directly (`python3 checks/<check>.py <file>` — the same checks `/check` runs on a whole run folder).

## Before you deliver
- Every mission has one file with the name written above, and every deliverable goes in `s02/`.
- Every number comes out of a file or a script you ran, not from your head — a check recomputes it.
