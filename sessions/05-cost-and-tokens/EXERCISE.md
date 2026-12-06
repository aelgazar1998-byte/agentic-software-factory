# Session 05 exercise — cost missions on the repo

The full lesson: your course page for session 05 (study notes + script). The worksheet: your course page. Here are the repo missions only — a script scores them, not guesswork, and every number comes out of a real run file or a practice file shipped with this session. Deliverable files go in the `s05` folder next to the repo, then score yourself at any moment:

```bash
python3 business-factory/sessions/05-cost-and-tokens/check_s05.py s05
```

Prices used by the practice data in every money question of this session: input 3.00 USD per million tokens · cached input 0.30 USD per million · output 15.00 USD per million (mission 16 uses one blended rate: 4.50 USD per million). Write costs in USD with 4 decimals, percentages with 2 decimals, ratios with 2 decimals. Data files under `sessions/05-cost-and-tokens/data/` are marked PRACTICE DATA — invented for training; the run files under `runs/` are the real saved archive of the factory.

## Mission 1 — idea 1: the steps are the bill
**Inputs:** the saved real run `runs/2026-12-03-offer-page-1/` and its `log.jsonl` (each line = one delivery = one step of the line).
**Do this:** (1) sanity first: `python3 checks/check_run.py runs/2026-12-03-offer-page-1` — it must PASS. (2) In Claude Code ask: "Write a script that reads runs/2026-12-03-offer-page-1/log.jsonl and prints: the number of lines, the number of distinct who roles, the sum of seconds, how many versions the writer delivered (result sent), and how many deliveries have result rejected. Run it and show me the output." (3) Write one sentence: why the bill grows with the number of steps, not with the price of one call.
**Deliverable:** `s05/t01-steps.md`: the script output and the sentence.
**Answer standard:** 17 lines. 4 roles. 513.19 seconds total. The writer delivered 2 versions. 1 rejection. The sentence says every step is a new billed call, so the step count is the new dimension of the bill.

## Mission 2 — idea 2: the three drivers of one task
**Inputs:** `sessions/05-cost-and-tokens/data/s05_calls.csv` — PRACTICE DATA, invented for training: 12 turns of one agentic task; each turn is one call with input_tokens, cached_tokens, output_tokens. Prices: the session prices above.
**Do this:** in Claude Code ask: "Write a script that reads sessions/05-cost-and-tokens/data/s05_calls.csv and prints: the number of turns; total input tokens; total cached tokens; the cache hit percentage (cached divided by input, times 100); the session cost with caching; the same cost if the cache hit were 0; and the ratio between the two costs." Then write one line naming the three cost drivers in order.
**Deliverable:** `s05/t02-call-drivers.md`.
**Answer standard:** 12 turns. 342,200 input tokens. 309,100 cached. Cache hit 90.33%. With cache 0.2595 USD. Without cache 1.0941 USD. Ratio 4.22. The line: input tokens, then the cache share, then the turn count.

## Mission 4 — idea 4: limited or unlimited — who pays for what
**Inputs:** `factory/agents/routing.md`, `factory/ROLES.md`, `factory/models.conf` (all read-only).
**Do this:** (1) Classify every factory role (orchestrator, analyst, brief-check, writer, reviewer, tester): a limited-intelligence task (routine — more intelligence buys nothing) or an unlimited one (judgment — more intelligence buys a better result), and write next to it the tier name routing.md gives it (cheap tier / mid tier / strong tier). (2) Copy verbatim from routing.md the money rule with the 3,000 cap. (3) Copy verbatim from ROLES.md the independence rule: which two roles must never share one engine, and why. In your deliverable, refer to engines only as cheap/mid/strong tier — do not spell engine names.
**Deliverable:** `s05/t04-tiers.md`: the table plus the two verbatim rules.
**Answer standard:** brief-check and analyst = limited, cheap tier. Writer and tester = mid tier. Reviewer = strong tier (judgment, unlimited). The money rule verbatim: any money or refund above 3,000 USD goes to the strong tier and a human follows up on the decision, whatever the classification. The independence rule: the reviewer must differ from the writer — one engine must not review its own work.

## Mission 5 — idea 5: does the team win, and what does it bill?
**Inputs:** `RESULTS.md` at the repo root — the measured comparison of separate roles versus one-chat on the same task (real runs of 2026-12-03).
**Do this:** in Claude Code ask: "Write a script that reads the comparison summary table in RESULTS.md and prints: the median total role seconds for separate roles, the same for one-chat, the ratio one-chat divided by separate rounded to 2 decimals, how many of the 3 separate-roles runs the reviewer passed on the first version, and the same for one-chat." Then write one sentence: which number shows the team won on quality, and which number shows what that win billed.
**Deliverable:** `s05/t05-team-bill.md`: the script output and the sentence.
**Answer standard:** separate roles 512.8 seconds, one-chat 1001.3 seconds, ratio 1.95. First version passed: separate 1/3, one-chat 0/3. The sentence ties 1/3 versus 0/3 to quality and 1.95 to the bill.

## Mission 9 — idea 9: one moving line breaks the cache
**Inputs:** `sessions/05-cost-and-tokens/data/s05_prompts.csv` — PRACTICE DATA, invented for training: the same 40-call session in two variants. Variant A keeps a "current time" line at the top of the system prompt; variant B moved that line into the last user message. Session prices apply.
**Do this:** in Claude Code ask: "Write a script that reads sessions/05-cost-and-tokens/data/s05_prompts.csv and prints, per variant: total input tokens, total cached tokens, the cache hit percentage with 2 decimals, and the session cost with 4 decimals; then the cost ratio A divided by B with 2 decimals." Then write one sentence: where the moving value must live so the prefix stays identical.
**Deliverable:** `s05/t09-cache-prefix.md`.
**Answer standard:** variant A: 0.00% cached, 2.5500 USD. Variant B: 97.53% cached, 0.4170 USD. Ratio 6.12. The sentence: the moving value goes to the last message, and the stable prefix stays first, byte-identical.

## Mission 10 — idea 10: trim a tool result once, at entry
**Inputs:** `sessions/05-cost-and-tokens/data/s05_tool_result.txt` — PRACTICE DATA, invented for training: one long tool result (a fake order dump).
**Do this:** (1) measure its exact character count. (2) Trim it once, at entry: keep the first 800 characters and the last 800 characters, and between them write the note line: `<N> characters removed`. (3) Compute kept characters, removed characters, and the saved percentage with 1 decimal. Save the trimmed result as `s05/t10-trimmed.txt` and the numbers in the deliverable. Then one line: why re-trimming the old results before every request costs more than it saves.
**Deliverable:** `s05/t10-trim-once.md` plus `s05/t10-trimmed.txt`.
**Answer standard:** original 6400 characters. Kept 1600. Removed 4800. Saved 75.0%. The trimmed file holds `4800 characters removed` in the middle. The line: re-editing already-stored messages changes them, and anything after the first changed message is billed as new input — trim once and leave it.

## Mission 16 — idea 16: the delegation bill
**Inputs:** `sessions/05-cost-and-tokens/data/s05_delegation.csv` — PRACTICE DATA, invented for training: the same task run twice — first as one chat session, then delegated to a coordinator chat plus 5 helpers. One column: total_tokens per participant. Blended rate: 4.50 USD per million tokens.
**Do this:** in Claude Code ask: "Write a script that reads sessions/05-cost-and-tokens/data/s05_delegation.csv and prints: the chat tokens, the helper tokens, the ratio helpers divided by chat with 1 decimal, the cost of the chat alone with 4 decimals, and the cost of the whole delegated run with 4 decimals." Then write one sentence: what you must count before you decide to delegate.
**Deliverable:** `s05/t16-delegation-bill.md`.
**Answer standard:** chat 180,000 tokens (0.8100 USD). Helpers 2,700,000 tokens. Ratio 15.0. Whole delegated run 12.9600 USD. The sentence: the helpers multiply the bill about 15 times, so the expected gain must be counted against the coordination cost before delegating.

## Mission 19 — idea 19: the brief is the whole world
**Inputs:** the real brief of the saved run: `runs/2026-12-03-offer-page-1/brief.md`, and `factory/ROLES.md` for what the writer inherits.
**Do this:** (1) Find each of the six brief elements in brief.md and copy one verbatim line as evidence for each: goal · why · where to search · forbidden · reply shape · when to stop. (2) From ROLES.md write the two inheritance lines: what the writer receives, and what it never sees. (3) One sentence starting with: anything not written in the brief...
**Deliverable:** `s05/t19-brief-map.md`: the six-row table plus the inheritance lines plus the sentence.
**Answer standard:** all six elements are present. The quotes: "A publish-ready offer page for one product" (goal), "must match the company files" (why), "company/prices_us.csv" (where to search), "no publishing tool at all" (forbidden), "writes `v1.md`" (reply shape), "at most 3 rounds" (when to stop). Inheritance: the writer gets brief + numbers + acceptance, and never the review. The sentence ends: it does not exist for the helper.

## Commands used from the repo
The cost missions measure saved files, so the factory slash commands (`/run-line`, `/check`, `/run-planted`, `/gate`) are not needed here. What you do use: `checks/check_run.py` (mission 1 sanity) and the session scorer `check_s05.py` — every mission is scored by it.

## Before you deliver
- Every mission has the file named above, in the `s05` folder.
- Every number comes out of a script you ran on the file — the scorer checks the numbers, not the effort.
- English only, USD only.
