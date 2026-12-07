# Session 09 exercise — repo missions

The full lesson: your course page for session 09 (study notes + script). Here are the repo missions only — a script scores them, not guesswork, and every number comes out of a script you ran on a real repo file. Deliverable files go in the `s09` folder next to the repo.

## Mission 1 — idea 1: the model sees IDs, not letters
**Inputs:** `company/tone.md` and the tokenizer trainer `sessions/09-models-local-finetuning/tools/tiny_bpe.py` (read its source — it is one screen, and it is the real algorithm).
**Do this:** from the repo root run exactly: `python3 sessions/09-models-local-finetuning/tools/tiny_bpe.py company/tone.md --merges 60 --probe "returns policy"`. Then answer three things: what the model actually sees instead of letters (name the IDs); how big the vocabulary you just built is and how it was built (what a merge is, and what a production vocabulary reaches — the course page names about 100,277); how many tokens the probe text becomes and what its first piece is.
**Deliverable:** `s09/t01-tokens.md`: the full tool output pasted, then the three answers.
**Answer standard:** the pasted output shows vocab size 316 (= 256 byte tokens + 60 learned merges), corpus 505 utf-8 bytes becoming 282 tokens (1.77 chars per token), and the probe "returns policy" as 12 tokens with first piece 're'. The answers say the model sees token IDs, not letters, and that context and cost are counted in tokens, not words.

## Mission 2 — idea 5: hallucinate on purpose, then let the tool catch it
**Inputs:** `checks/check_numbers.py`, `checks/check_claims.py`, `company/expenses.csv`.
**Do this:** (1) write `s09/t02-invented-report.md` holding these two lines: `The November expenses were 2000000 USD, and this is the cheapest month we ever had.` and a check line `check: expenses.csv 2026-11 total_usd=2000000`. (2) run `python3 checks/check_numbers.py s09/t02-invented-report.md` and `python3 checks/check_claims.py s09/t02-invented-report.md` and paste both FAIL outputs verbatim. (3) write the mapping in your own words: the context window is the working memory, the parameters are a vague recollection — why that makes an invented number inevitable, and why the fix in this repo is a tool that recomputes, not a promise to be honest.
**Deliverable:** `s09/t02-hallucination.md`: the invented report, the two FAIL outputs verbatim, and the mapping.
**Answer standard:** 2000000 invented; the numbers check FAILs with "recompute gave 1806200" and "not derived from the file"; the claims check FAILs with "claim without a source"; the mapping names both context window and parameters and lands on the tool (check_numbers recomputing from company/) as the fix.

## Mission 3 — idea 6: one token cannot do arithmetic; steps can
**Inputs:** `factory/agents/analyst.md`, `company/expenses.csv`, `checks/check_numbers.py`.
**Do this:** (1) quote the analyst's one rule from `factory/agents/analyst.md`. (2) write and run a small script (stdlib csv) that prints the `total_usd` of month 2026-11 in `company/expenses.csv`, and write the analyst check line for the result in the exact format from the agent file. (3) run `python3 checks/check_numbers.py s09/t03-thinking.md` and paste the PASS. (4) two sentences: why the one-shot answer is a guess (all the work would have to happen in one forward pass), and how spreading the work over steps — read, filter, add, recompute — makes it checkable.
**Deliverable:** `s09/t03-thinking.md`: the rule quoted, the script, its output, the check line, the PASS pasted, and the two sentences.
**Answer standard:** the rule "numbers come from a script, not from your head" is quoted; the script prints 1806200; the check line reads `check: expenses.csv 2026-11 total_usd=1806200`; the pasted verdict is PASS.

## Mission 4 — idea 12: choose the engine by the problem, not the leaderboard
**Inputs:** `factory/models.conf`, `factory/agents/routing.md`, `factory/ROLES.md`, `factory/delegation/local.md`.
**Do this:** (1) count the roles the factory actually has: `grep -c '^[a-z-]*=' factory/models.conf`, and list them. (2) build a table: role | the task it actually does | tier per `factory/agents/routing.md` | the engine rule the repo sets for it. (3) name the three repo rules that beat any leaderboard: the independence rule (the reviewer must differ from the writer), the money rule above 3,000 USD, and the check-fail promotion. (4) quote the local card's price line and its honest warning, and say what `factory/ROLES.md` answers about fine-tuning in this repo.
**Deliverable:** `s09/t04-model-choice.md`: the count, the list, the table, the three rules, the local trade-off, the fine-tuning answer.
**Answer standard:** 5 roles: analyst, writer, brief-check, reviewer, tester. Tiers cheap, mid, strong appear with the tasks mapped (analyst and brief-check easy/cheap; writer, reviewer, tester medium/mid). The independence rule says the reviewer must differ from the writer. The money rule says above 3,000 USD it is the strong tier and a human follows up. The promotion rule says a failed check moves the work up one tier. The local card says $0 per token but warns of more FAIL rounds, and ROLES.md says nothing here is fine-tuned — behavior comes from the agent file, the skill, the tool limits and the isolation.

## Mission 5 — idea 13: open weights and a local engine — what stays home
**Inputs:** `company/customers.csv`, `company/staff.csv`, `company/support_tickets.csv` (headers and row counts only), `factory/delegation/local.md`, `tools/run_line.py` (the override order at the top of `factory/ROLES.md`).
**Do this:** (1) script the row counts of the three files and name the private columns you can see in the headers. (2) write a policy of about five lines: which roles may run on a local engine and why, which role never, which files must not leave the machine, and what each hosted role actually receives instead of the raw private files. (3) one sentence on hosted API versus weights you serve yourself (rent versus own).
**Deliverable:** `s09/t05-local-open.md`: the counts, the private columns, the policy, the sentence.
**Answer standard:** 1800 customers, 120 staff, 120 tickets; email (and names) named as private columns; the policy allows the analyst and brief-check roles on a local engine ($0 per token) and never the reviewer; the private files "must not leave the machine" (the card's air-gapped use case); the last sentence contrasts renting a hosted model with owning the weights.

## Mission 6 — idea 16: plan a tuned on-device model, and do the size math
**Inputs:** `company/support_tickets.csv`, `factory/ROLES.md` (the Fine-tuning section), `sessions/09-models-local-finetuning/tools/edge_math.py`.
**Do this:** (1) script the total ticket count, the count per category, and how many are resolved. (2) quote the bar `factory/ROLES.md` sets for when fine-tuning is worth it. (3) write the plan honestly: is what you counted enough; how many checked examples you need and how you generate them (synthetic examples from a big model, then each one checked); the narrow task you choose. (4) run `python3 sessions/09-models-local-finetuning/tools/edge_math.py --params 270000000` and paste the output; state which file size ships on a phone and why.
**Deliverable:** `s09/t06-finetune-edge.md`: the counts, the bar quoted, the plan, the size output pasted, the shipping decision.
**Answer standard:** total 120 tickets, 7 categories with kitchen-small the biggest at 57, and 89 resolved. The bar: a narrow high-volume task with 500+ checked examples and a cost a smaller tuned model would cut. The plan says 120 is below the bar and generates synthetic examples that get checked (any total above 500 works). The pasted math shows 540.0 MB at 16 bits, 135.0 MB at 4 bits, and 8 times smaller from 16 bits to 2 bits; the phone picks the 4-bit (or smaller) size.

## Commands used from the repo
No production-line command this session — the missions run the check scripts directly (`checks/check_numbers.py`, `checks/check_claims.py`), which is what `/check` wraps, plus the two session tools under `sessions/09-models-local-finetuning/tools/`.

## Before you deliver
- Every mission has one file with the name written above.
- Every number comes out of a script you ran on the repo files, not from your head.
- Score yourself: `python3 sessions/09-models-local-finetuning/check_s09.py <your s09 folder>` — it must print PASS on all six.
