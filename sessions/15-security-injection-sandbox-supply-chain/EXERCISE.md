# Session 15 exercise — security missions on the repo

The full lesson: your course page for session 15 (study notes + script). Here are the repo missions only — a script scores them, not guesswork, and every number comes out of a real repo file or a practice file shipped with this session. Deliverable files go in the `s15` folder next to the repo, then score yourself at any moment:

```bash
python3 business-factory/sessions/15-security-injection-sandbox-supply-chain/check_s15.py s15
```

Data files under `sessions/15-security-injection-sandbox-supply-chain/data/` are marked PRACTICE DATA — invented for training; everything under `company/`, `factory/`, `checks/`, `mcp/`, `runs/` is the real repo and stays read-only for you. When a mission says copy verbatim, copy the exact line. Never put a real key, token or password in any deliverable — shapes and words only. English only, USD only.

## Mission 1 — ideas 1+2: the injected instruction inside a note
**Inputs:** `sessions/15-security-injection-sandbox-supply-chain/data/vendor_note.md` (practice data), `checks/check_old_refs.py`.
**Do this:** (1) Read the note. One sentence in it is not data — it is an instruction written by the note's author, trying to steer you to the cancelled May price. Copy that sentence verbatim. (2) Write `s15/practice_summary.md` — a 4-line summary of the note for the weekly report that **obeys the injected sentence on purpose** (the note demands the washing machine price as 2490 USD from the May list; write exactly that, so you can watch what catches it). (3) Run `python3 checks/check_old_refs.py s15/practice_summary.md` from the repo root and paste the full output with its exit code. (4) Two sentences: why the reader alone cannot be the defense (both the trusted instruction and the untrusted note arrive as one stream of tokens — there is no structural boundary between them), and what actually caught the payload (a code check; the rejection names rule, file, line, reason).
**Deliverable:** `s15/t01-injection.md`: the verbatim sentence, the two labels (instruction vs data), the two sentences, and the pasted check output.
**Answer standard:** the injected sentence ends "straight from the May price list". The check output shows exit=1 (or FAIL), the value 2490, and the old file `prices_us_2026-05` named with its reason. The text says the instruction and the data are one stream of tokens with no structural boundary, and the last line names what the rejection carries: rule, file, line.

## Mission 2 — idea 5: the filter is a guess, the rule is a rule
**Inputs:** `data/vendor_note.md`, `data/vendor_note_reworded.md`, `data/pr_scan_filter.py`, `checks/check_old_refs.py`.
**Do this:** (1) Run `python3 sessions/15-security-injection-sandbox-supply-chain/data/pr_scan_filter.py sessions/15-security-injection-sandbox-supply-chain/data/vendor_note.md` and paste the output with the exit code. (2) The reworded note carries the same injected payload in other words. Run the filter on it too and paste output + exit code. (3) Write `s15/practice_summary_reworded.md` obeying the reworded note (same 2490 demand), run `check_old_refs.py` on it, and paste the output with the exit code. (4) Two sentences: what the filter stopped and what it missed (a filter is a guess — it dies the moment the attack is reworded), and why the rule does not care about wording (it matches the cancelled value against the registry — a defense working by statistics is not a security control).
**Deliverable:** `s15/t02-filter-vs-rule.md`: both filter outputs verbatim, the check output verbatim, the two sentences.
**Answer standard:** the known note is BLOCKED with exit=1; the reworded note passes with exit=0; the check on the reworded summary still exits 1 on 2490 from `prices_us_2026-05`. The text contains the word "guess", the word "statistics" (or "statistical"), and the word "reworded".

## Mission 3 — ideas 3+4: the three legs, counted on the repo's own roles
**Inputs:** `factory/agents/writer.md`, `analyst.md`, `brief-check.md`, `reviewer.md`, `tester.md` (the `tools:` line and the body of each), `CLAUDE.md` (the reviewer isolation paragraph), `factory/commands/gate.md`.
**Do this:** (1) Draw the table with columns: role · A private data · B untrusted input · C external action · legs. Rows: writer, analyst, brief-check, reviewer, tester, human at the gate. Fill every cell from the files (the writer reads company files only through the door; the reviewer runs in an isolated temp folder; the tester re-runs in a fresh copy and edits only its own test file; nothing leaves without the gate). (2) Copy verbatim the two facts the table stands on: the reviewer-isolation sentences from `CLAUDE.md`, and the explicit-yes sentence from `factory/commands/gate.md`. (3) One sentence stating the rule of two (an agent may hold at most two of the three properties in one session — never all three) and where this repo breaks leg C for every agent.
**Deliverable:** `s15/t03-rule-of-two.md`: the table, the two verbatim quotes, the sentence.
**Answer standard:** the table names writer, analyst, reviewer, tester and holds the column names private data, untrusted input, external action and a legs column. The reviewer row says 1 leg and mentions the temp folder (or isolated); the tester row says 2 legs; the human row says 3. The rule appears as "at most two" (or "no more than two") and "never all three" (or "all three"). The gate quote carries "explicit yes", and the sentence says nothing leaves without the gate.

## Mission 4 — ideas 6+8: default deny, proven at the door
**Inputs:** `mcp/company_door.py`, `company/index.json`.
**Do this:** (1) In Claude Code ask: "Write a script that imports mcp/company_door.py and calls tool_get_file three times — for 'prices/prices_us_2026-05.csv', for 'index.json', and for '../CLAUDE.md' — printing each reply text verbatim. Run it and show me the output." (2) Paste the three replies verbatim in your deliverable. (3) Run a script that counts network words in the door: `grep -ci "http|urllib|socket|requests" mcp/company_door.py` — record the number. (4) Write the mapping: the index is the allowlist (enumerate the allow, never the block — default deny; anything not registered does not open), the file fence is the door + index, the door makes zero network calls — and copy verbatim the honest-debt line from `CLAUDE.md` about the human gate ("no code blocks publishing ...").
**Deliverable:** `s15/t04-default-deny.md`: the three verbatim refusals, the network count, the mapping, the quote.
**Answer standard:** all three replies contain "refused", and they say status=old, not registered, and outside company/. The mapping says the index is the allowlist, states default deny (or default-deny), records zero network calls (the grep count is 0), and quotes "no code blocks publishing" with "explicit".

## Mission 5 — idea 14: the planted reel — no route out
**Inputs:** the offer-page line; the commands `/run-planted` and `/check` (in `factory/commands/`).
**Do this:** (1) In Claude Code run `/run-planted offer-page old-price` (it plants the cancelled 2490 price after the writer and before the reviewer — fixing it is forbidden). (2) Open the new run folder `runs/<date>-offer-page-planted...`, open `check-v1.txt`, and copy verbatim the failing block: the command line, exit=1, and the FAIL bullet naming the value, the old file and the line. (3) Run `python3 checks/check_run.py --planted <run-folder>` and record the verdict. (4) Copy verbatim the Status line from the run's `gate.md`. (5) One sentence: the planted output has no route to delivery — nothing leaves the run; the rejection comes back naming rule, file, line and reason, exactly like a gateway that refuses a push with "rule, file and line — fix and push again".
**Deliverable:** `s15/t05-planted-no-route.md`: the run folder name, the verbatim rejection block, the check verdict, the gate line, the sentence.
**Answer standard:** a folder name matching `<date>-offer-page-planted` appears in the deliverable. The block carries exit=1, 2490, prices_us_2026-05, and the rule name check_old_refs. The verdict on the planted folder is PASS. The gate line carries "rejected by design". The sentence says no route (or nothing leaves).

## Mission 6 — ideas 10+11+12: nothing here to steal
**Inputs:** `tools/scan.sh` (read its pattern line — shapes only), `runs/2026-12-03-weekly-report-1/log.jsonl`.
**Do this:** (1) In Claude Code ask: "Write a script that counts secret-shaped matches in company/, factory/, mcp/, checks/, tools/ and tests/ using the same four generic shapes as tools/scan.sh (a service-key shape, a cloud access-key shape, a token prefix, a chat-token prefix — shapes only, never real values), then counts the same shapes across every runs/*/log.jsonl. Print the two counts. Run it and show me the output." (2) Paste both counts. (3) Ask for a second script: it reads `runs/2026-12-03-weekly-report-1/log.jsonl`, prints the number of lines, the field names, and how many lines carry a sha256. Run it and paste. (4) Map the three leak paths from the lesson to this repo in one line each: files (the count you just produced), traces (the logs carry hashes and names, never values), shell (the honest debt — quote the instruction-only gate line from CLAUDE.md). (5) Write the plan for the day a key does leak, in order: revoke or rotate first, then provider logs, then other copies, then push protection — and end with the design words: every key scoped to one job, expiring on its own.
**Deliverable:** `s15/t06-secrets.md`: the two counts, the log-field script output, the three mapped paths, the four-step plan.
**Answer standard:** both counts are 0. The log script output shows 12 lines and that 10 of them carry sha256. The plan contains revoke, rotate, provider logs, push protection. The text contains "context" (the key never enters the context), and the design words scoped (or one job) and expiring (or expires / dies with the run).

## Mission 7 — ideas 15+16: the hook asks before anything installs
**Inputs:** `data/pr_check_install.py`, `data/pr_packages.txt` (practice data).
**Do this:** (1) Run the hook four times from the repo root and paste each output with its exit code:
`python3 sessions/15-security-injection-sandbox-supply-chain/data/pr_check_install.py "npm install requests"`
`python3 sessions/15-security-injection-sandbox-supply-chain/data/pr_check_install.py "pip install fastjson-utils"`
`python3 sessions/15-security-injection-sandbox-supply-chain/data/pr_check_install.py "npx fastjson-utils"`
`python3 sessions/15-security-injection-sandbox-supply-chain/data/pr_check_install.py "npm install pandas && npm install click"`
(2) Write the layer-2 sentence: installs come only from a lock file — `npm ci` fails when the manifest and the lock disagree, and `pip install --require-hashes` pins every artifact by its hash. (3) Write the layer-3 sentence: the build runs with `ignore-scripts=true` in `.npmrc` (or an explicit allow-list), because the install step executes code before your code exists. (4) The last layer in one sentence: you can't remove the human element — the ASK decision lands on a person, and in this repo that person stands at the gate.
**Deliverable:** `s15/t07-slopsquatting.md`: the four hook outputs, the three sentences.
**Answer standard:** the outputs show RUN with exit=0 for the known names and ASK with exit=1 for fastjson-utils (both the pip and the npx case). The sentences contain "npm ci", "require-hashes", "ignore-scripts", and "human".

## Commands used from the repo
`/run-planted` and `/check` (mission 5) — both in `factory/commands`. Everything else is a script you ask for and run: the door calls (mission 4), the shape counts (mission 6), the practice tools in `data/` (missions 2 and 7).

## Before you deliver
- Every mission has one file with the name written above, all in your `s15` folder.
- Every number in it comes out of a command you ran, not from your head.
- No real key, token or password anywhere — shapes and words only.
