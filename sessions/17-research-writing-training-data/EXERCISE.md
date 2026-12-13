# Session 17 exercise — repo missions

The full lesson: your course page for session 17 (study notes + script). Here are the repo missions only — a script scores them, not guesswork. The session's ideas: a wrong answer arrives in the same confident tone as a right one; a citation says where a claim came from, not that the source says it; slop is caught by load-bearing patterns, not typography; synthetic data rides on a pipeline that can collapse — and this repo already contains working proofs of every one of them. Deliverable files go in the `s17` folder next to the repo.

## Mission 1 — idea 1: the confident wrong revenue
**Inputs:** `company/orders.csv`, `company/customers.csv` (the market comes from the customer's country: US / UK), and `company/finance/month_close.csv` (the 2026-10 row).
**Do this:** ask an agent "what was our October revenue?" and it answers in the same confident tone whether the number is real or invented — from the outside there is no warning sign. Prove it: run this script from the repo root and paste its output:
```
python3 - <<'EOF'
import csv
country = {r['customer_id']: r['country'] for r in csv.DictReader(open('company/customers.csv'))}
us = uk = 0.0
n_us = n_uk = 0
for r in csv.DictReader(open('company/orders.csv')):
    if r['date'].startswith('2026-10'):
        t = float(r['total_amount'])
        if country.get(r['customer_id']) == 'UK':
            uk += t; n_uk += 1
        else:
            us += t; n_us += 1
print('true US 2026-10: %s (%d orders) | true UK: %s (%d orders)' % (format(round(us), ','), n_us, format(round(uk), ','), n_uk))
print('written in finance/month_close.csv 2026-10: revenue_us_usd = 26,047,320')
print('gap written - true US: %s' % format(26047320 - round(us), ','))
EOF
```
Then write the receipt lines the factory demands under the numbers: `Source: company/orders.csv (markets from company/customers.csv)` and `check: finance/month_close.csv 2026-10 revenue_us_usd=<the true number>`. Then run `python3 checks/check_numbers.py --company`, note its exit code, and paste the line it prints about month_close. Finish with one sentence: what makes the written report a lead, not a verdict.
**Deliverable:** `s17/t01-trust.md`: the script output, the Source and check lines, the checker's line and exit code, and the sentence.
**Answer standard:** the true US October revenue is 25,841,020 (2,816 orders) and the true UK is 206,300 (191 orders). The written cell is 26,047,320 — the UK total was mixed into the US column — so the gap is 206,300. The checker exits 1 and prints "written as 26047320 but should be 25841020". The sentence says both answers look identical from the outside (same tone, no warning sign) and the written report is a lead worth checking, not a verdict.

## Mission 2 — idea 4: the receipt check
**Inputs:** the README claim "generated the full company/ (401 products, 6000 orders, 1800 customers, 120 employees) + answers.json.", the four files behind it (`company/products.csv`, `orders.csv`, `customers.csv`, `staff.csv`), and `tests/fixtures/bad_report.md` (a claim with a real-looking citation).
**Do this:** (1) count the data rows yourself (header excluded) and paste the output:
```
for f in products orders customers staff; do python3 -c "import csv;print('$f.csv data rows:', sum(1 for _ in csv.reader(open('company/$f.csv')))-1)"; done
```
(2) a verdict table: claim | what its citation is | does the source actually say it | supported / not supported. Note which file holds the "employees". (3) the fixture claim "The washing machine at 2490 USD, special offer! (this is the cheapest in the market)" cites `company/prices/prices_us_2026-05.csv` — a file that really exists. Open its entry in `company/index.json`, run `python3 checks/check_old_refs.py tests/fixtures/bad_report.md`, and decide: is the claim supported by the source it cites? (4) `answers.json` claims about itself in `generated_by` — supported or not?
**Deliverable:** `s17/t04-receipts.md`: the count output, the verdict table, the checker output.
**Answer standard:** 401 / 6000 / 1800 / 120 — all four README claims supported (the "employees" live in staff.csv; the receipt check maps the word to the file, it does not assume). The fixture claim is NOT supported: the cited price list is cancelled (status old, refused by the door), the approved price is 2990, and check_old_refs exits 1 with "cites an old file". answers.json says its answers are "recomputed from the same data in company/, never hand-written" — supported. The rule the mission proves: a citation tells you where a claim came from, not that the source says it.

## Mission 3 — idea 6: the jury and the librarian
**Inputs:** `factory/agents/reviewer.md`, `mcp/company_door.py`, `company/index.json`.
**Do this:** (1) the jury pattern: from reviewer.md quote which two files the reviewer is allowed to see, its Bash rule, and what its verdict is (a table + one word — an opinion backed by items, not a fact). (2) the librarian pattern: the door holds the company's data dictionary. Run the door on the cancelled price list and paste the refusal verbatim:
```
python3 -c "import sys; sys.path.insert(0,'mcp'); import company_door as d; print(d.tool_get_file({'path':'prices/prices_us_2026-05.csv'}))"
```
(3) run a script that counts the files with `status` = old in `company/index.json` and prints their names. (4) two sentences: what breaks if the reviewer also received the writer's brief, and what breaks if every agent had no door (each guessing its own data dictionary).
**Deliverable:** `s17/t06-jury.md`: the quotes, the refusal verbatim, the old-file list, the two sentences.
**Answer standard:** the reviewer sees acceptance.md + the output and nothing else ("only those two files"), Bash for inspection only, and returns a table + PASS or FAIL — a verdict, not a rewrite. The refusal says "marked status=old" with the reason "cancelled price list". Three old files: pages/offer-fryer-2026-10.md, prices/prices_us_2026-05.csv, support/claim-cl-0914.md. The sentences: with the brief attached the juror stops being independent (it sees what the writer wanted to see); without the door every agent guesses its own data dictionary and the confident wrong answer wins.

## Mission 4 — idea 8: slop — load-bearing vs typography
**Inputs:** `sessions/17-research-writing-training-data/data/claims-draft.md` (PRACTICE DATA — invented for training) and `sessions/17-research-writing-training-data/data/slop-sample.md` (PRACTICE DATA — invented for training).
**Do this:** (1) run `python3 checks/check_claims.py sessions/17-research-writing-training-data/data/claims-draft.md` — paste the output and the exit code. (2) copy the draft into your `s17` folder and fix it: the current price from `company/prices_us.csv` (not the cancelled one) and a `Source: company/<file>` line under every claim. Rerun the check — paste the PASS line. (3) the ceiling: the draft's second line promises delivery with no source at all — why did the checker stay silent? Read the marker list at the top of `checks/check_claims.py` and answer in one sentence. (4) in slop-sample.md, list which planted lines are load-bearing (a reader would act on them and no source exists) and which are typography only. (5) count the em dashes (`grep -o '—' sessions/17-research-writing-training-data/data/slop-sample.md | wc -l`) and answer: how many claims change if you delete every one of them?
**Deliverable:** `s17/t08-slop.md`: the FAIL output, the fixed file, the PASS output, the ceiling sentence, the two lists, the em-dash count and the claims-changed number.
**Answer standard:** the FAIL prints "claim without a source" on the line "The Atlas Home fryer is the cheapest in the market at 2490 USD." (exit 1). The fix uses 2990 with `Source: company/prices_us.csv` and the rerun prints "PASS — every claim has a source from company/.". The silence: the second line starts "Guaranteed" with a capital G while the marker list is lowercase — a rule checks its rules, nothing more. Load-bearing: "Experts believe it plays a crucial role in the perfect morning routine." (vague sourcing) and "a pivotal moment in the evolution of home brewing" (inflated importance, unsourced). Typography: the em dashes, the rule of three, "It's not a kettle, it's a morning companion", and the pet words. The file holds 4 em dashes and deleting every one changes 0 claims — the real tell is confidence without a citation behind it.

## Mission 5 — idea 11: this repo itself is a synthetic-data pipeline
**Inputs:** `tools/make_company.py`, `answers.json`, `checks/`, `factory/agents/reviewer.md`, `runs/2026-12-03-weekly-report-1/log.jsonl`.
**Do this:** (1) run and paste the output:
```
python3 -c "import json;a=json.load(open('answers.json'));print('planted problems:', len(a['problems']));[print(' ', k) for k in sorted(a['problems'])];print('generated_by:', a['generated_by'])"
```
(2) map the pipeline components to repo files, one line each: seeds + metadata (what the seeded generator is and what answers.json records), generator (which script writes the whole company), validators (which checks recomputes every cell instead of trusting it), judge (which agent reviews independently), retry (which field in log.jsonl counts redos per delivery), and what happens to a record that fails (where planted problems stay, and why they are never "fixed"). (3) quote the line in make_company.py about the seed and byte-for-byte equality.
**Deliverable:** `s17/t11-pipeline.md`: the script output and the six-component map with the quotes.
**Answer standard:** 7 planted problems, at least three named verbatim: old_price_on_page, month_close_mixed_market, stock_shown_available_but_reserved. generated_by says "recomputed from the same data in company/, never hand-written". The map: tools/make_company.py generates everything from seed=20261203 ("Same seed = same files byte for byte"), checks/check_numbers.py recomputes the cells, factory/agents/reviewer.md judges item by item, "attempts" in log.jsonl counts the redos, and the planted problems stay in place on purpose — they are the evidence the checks work (the rejection reel is never repaired).

## Mission 6 — idea 13: run the collapse
**Inputs:** `sessions/17-research-writing-training-data/tools/collapse_sim.py` (PRACTICE TOOL — invented for training; standard library only).
**Do this:** run `python3 sessions/17-research-writing-training-data/tools/collapse_sim.py` twice — confirm the output is identical (a seeded run). Paste the full output, then answer: (1) which color vanished first, and why exactly that one; (2) what each guard changed — the 10 percent real anchor and the accumulate rule; (3) one sentence: why "just draw more" is not a guard.
**Deliverable:** `s17/t13-collapse.md`: the pasted output and the three answers.
**Answer standard:** purple (1 marble) vanished at generation 1 — the rare dies first; yellow followed at generation 4, green at 10, blue at 17, and the baseline ended in one color (red 20) with nothing left to vary. The guards: mixing 2 real marbles into every generation keeps 5 colors; accumulate (never throw away old jars) keeps 5 colors with the rarest at 7 marbles. The summary line reads "baseline 1, anchor 5, accumulate 5". Drawing more only delays the fall — the guards are real data in the mix and keeping the old data.

## Mission 7 — idea 15: the adapter math the factory refuses to need
**Inputs:** `factory/ROLES.md` (the Fine-tuning section) and python3.
**Do this:** (1) quote the line that says whether anything in this repo is fine-tuned, and the four things that specialize each role instead. (2) find the threshold: after how many checked examples does the repo say tuning becomes worth it? (3) run and paste:
```
python3 -c "
M = 1024 * 3584
r = 16
lora = 1024*r + r*3584
print('one matrix: %d x %d = %d weights' % (1024, 3584, M))
print('rank %d adapter: A %d + B %d = %d trainable (%.2f percent)' % (r, 1024*r, r*3584, lora, lora/M*100))
print('adapter in 16-bit: %d bytes' % (lora*2))
print('752M model: 16-bit %d MB vs 4-bit %d MB' % (752_000_000*2//10**6, 752_000_000//2//10**6))"
```
(4) two sentences: what a fine-tune can learn from your examples (format, style, one repeated job) and what it cannot (facts it never saw — which is why the test set stays outside the training data).
**Deliverable:** `s17/t15-lora.md`: the quotes, the threshold, the pasted output, the two sentences.
**Answer standard:** "no model in this repo is fine-tuned." — each role is specialized by its agent file, its skill, its tool limits, and its isolation. Tuning becomes worth it at 500+ checked examples. The math: one matrix 1024 x 3584 = 3670016 weights; a rank 16 adapter is A 16384 + B 57344 = 73728 trainable numbers = 2.01 percent, 147456 bytes in 16-bit; the 752M-weight model is 1504 MB at 16-bit vs 376 MB at 4-bit. The sentences: a fine-tune learns the shape of your examples, not new facts — the facts must already be true in the data, and the test set must never leak into it.

## Commands used from the repo
`python3 checks/check_numbers.py --company` (mission 1) · `python3 checks/check_claims.py <file>` and `python3 checks/check_old_refs.py <file>` — the same checks `/check` runs (missions 2 and 4) · the company door `get_file` (mission 3) · `python3 sessions/17-research-writing-training-data/tools/collapse_sim.py` (mission 6). `/run-line`, `/run-planted` and `/gate` are not needed here: session 17 is proven on saved evidence (`runs/`), the company files, and practice data.

## Before you deliver
- Every mission has one file with the name written above, in your `s17` folder.
- Every number comes out of a script you ran on the repo files — never from your head.
- Score yourself: `python3 sessions/17-research-writing-training-data/check_s17.py <your s17 folder>` — all seven missions must print PASS.
