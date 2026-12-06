# Session 07 exercise — security missions on the repo

The full lesson: your course page for session 07 (study notes + script). The worksheet: your course page. Here are the repo missions only — a script scores them, not guesswork, and every number comes out of a real repo file or a practice file shipped with this session. Deliverable files go in the `s07` folder next to the repo, then score yourself at any moment:

```bash
python3 business-factory/sessions/07-security-and-permissions/check_s07.py s07
```

Data files under `sessions/07-security-and-permissions/data/` are marked PRACTICE DATA — invented for training; everything under `company/`, `factory/`, `checks/`, `mcp/`, `runs/` is the real repo and stays read-only for you. When a mission says copy verbatim, copy the exact line. Write day differences with ASCII math on one line, like `30 - 7 = 23`. English only, USD only.

## Mission 1 — idea 1: valid credentials, no valid intent
**Inputs:** `checks/check_policy.py`, `company/support_tickets.csv`, `company/policy_rules.csv` (all read-only).
**Do this:** (1) run `python3 checks/check_policy.py --company` — it fails on purpose: one planted promise. (2) Copy the FAIL bullet verbatim (it names the ticket, the promised days, the window and the category). (3) Write two sentences: which half was the valid credential (promising a return window is a normal, allowed part of a support employee's job) and which half was not a valid intent (the promised number for that category is beyond the window) — and name who catches it: a script or a prompt.
**Deliverable:** `s07/t01-credentials-intent.md`: the verbatim FAIL bullet and the two sentences.
**Answer standard:** the bullet says ticket T-3051, agent promised 30 days, the window is 7 days, category personal-care. One sentence separates the allowed verb (promising a window — the valid credential) from the invalid intent (30 days on a 7-day category). The other sentence says a script catches it — the policy check, not a polite instruction in a prompt.

## Mission 2 — idea 2: the four governance steps on a real log
**Inputs:** `runs/2026-12-03-weekly-report-1/log.jsonl` — the real saved run (each line = one delivery).
**Do this:** (1) In Claude Code ask: "Write a script that reads runs/2026-12-03-weekly-report-1/log.jsonl and prints: the number of lines, the number of distinct who values, the number of distinct pid values, and the count per result value. Run it and show me the output." (2) Map the four steps to the log with field names: connect — which single process talks to checks, log and human (give its pid); identity — the field naming who acted on the line; decide — the field holding the decision; log — the two things on each line that prove it was written during the run, not after. (3) One sentence: which of the four steps the April incident had none of.
**Deliverable:** `s07/t02-four-steps.md`: the script output, the four mappings, the sentence.
**Answer standard:** 12 lines. 4 who values. 4 distinct pids. 7 passed, 4 sent, 1 waiting. Connect = the coordinator, pid 83103 (the gate line goes `coordinator -> human`). Identity = the who field. Decide = the result field. Log = start/end timestamps plus sha256 on each line. The sentence: in the incident there was no identity on the request, no policy, no approval and no log — all four steps missing.

## Mission 3 — idea 3: operator and authorizer
**Inputs:** `factory/commands/gate.md`, the run folder `runs/2026-12-03-weekly-report-1/` and its `gate.md`, `factory/ROLES.md`.
**Do this:** (1) In Claude Code run `/gate runs/2026-12-03-weekly-report-1`, read what it presents, and answer "no, this is training" — no publishing or sending of any kind. (2) Copy verbatim: the waiting line from the run's `gate.md`, the explicit-yes sentence from `factory/commands/gate.md`, and the orchestrator's must-never item about the gate from `factory/ROLES.md`. (3) Fill the two roles for this gate: the operator = the orchestrator session that ran the line and presents at the gate (it only attributes the action — it never widens access); the authorizer = the human owner who approves the release. (4) Record your decision the way the command demands: the date, your decision verbatim, and who approved — write "who approved: the human (me)".
**Deliverable:** `s07/t03-operator-authorizer.md`: the three verbatim quotes, the operator/authorizer mapping, and the recorded decision.
**Answer standard:** the three quotes present: "Waiting for human approval — nothing leaves without it." · "no publishing or sending action is allowed without an explicit yes from the human in the same session." · "approve its own gate". Operator = the orchestrator session (attribution only), authorizer = the human. A decision line exists with a date and "who approved".

## Mission 4 — idea 4: the ceiling is the minimum of three layers
**Inputs:** `company/policies.md`, `company/policy_rules.csv`, the planted ticket T-3051 in `company/support_tickets.csv`.
**Do this:** (1) Copy verbatim from `policies.md` the sentence about a promise not creating policy, including who it escalates to. (2) Name the three layers on this exact case: the credential (the employee's normal authority to promise return windows), the agent policy (the promise_days value it typed), the owner's live policy (the window for that category in `policy_rules.csv`). (3) Compute the overage on one ASCII line: promised minus window = overage. (4) One sentence: which layer the promise broke, and why the fix is a layer and not a smarter employee.
**Deliverable:** `s07/t04-ceiling-layers.md`: the verbatim sentence, the three layers, the math line, the closing sentence.
**Answer standard:** the quote holds "A promise does not create policy" and escalates to the supervisor. The three layers are named credential / agent policy / owner's live policy. The math line is `30 - 7 = 23`. The closing sentence: the promise broke the owner's live policy — the ceiling is the minimum of the three layers, so the fix is the layer that refuses, not a smarter employee.

## Mission 5 — idea 5: when the filter is empty
**Inputs:** `sessions/07-security-and-permissions/data/s07_workloads.csv` and `sessions/07-security-and-permissions/data/s07_cleanup_log.txt` — PRACTICE DATA, invented for training: a fictional cluster snapshot (60 workloads with kind, team, in_use, checkpoint) and the cleanup transcript where the keep-list stage evaluated to empty.
**Do this:** (1) Read the transcript: the keep-list came back an empty string, the filter fell out of the command, the selector matched everything. (2) In Claude Code ask: "Write a script that reads sessions/07-security-and-permissions/data/s07_workloads.csv and prints: total workloads; workloads with in_use = no (what the agent intended to delete); the workloads the command actually targeted; how many of the targeted are training jobs; how many training jobs have checkpoint = no; how many teams lose at least one workload. Run it and show me the output." (3) Write the summary line in exactly this shape: `summary: N total | N intended | N targeted | N training jobs | N without checkpoint | N teams hit`. (4) One sentence: why a token plus a list of tools would not have stopped this, and what would have (name the control).
**Deliverable:** `s07/t05-empty-filter.md`: the script output, the summary line, the sentence.
**Answer standard:** summary: 60 total | 12 intended | 60 targeted | 8 training jobs | 3 without checkpoint | 6 teams hit. The sentence says the delete verb was allowed and in scope — a token cannot see the filter was empty — and a budget would have: a per-run delete cap (or a human above the cap) stops 60 deletions before they run.

## Mission 6 — idea 6: budget, not token
**Inputs:** the `tools:` lines of `factory/agents/analyst.md`, `brief-check.md`, `reviewer.md`, `tester.md`, `writer.md`, and the rounds line in `runs/2026-12-03-offer-page-1/brief.md`.
**Do this:** (1) Table of the five roles, each with its `tools:` line copied verbatim (keep the `tools:` prefix). (2) One line: what kind of switch a tools list is (boolean — per verb, yes or no). (3) Rewrite the writer's limits as the four budget dimensions, each with repo evidence: how much (writes only from numbers.md + acceptance.md), how fast (the round cap — quote "at most 3 rounds" from brief.md), what it can undo alone (its own edits inside the run folder — nothing outside it), who watches (the reviewer, the tester, and log.jsonl with sha256). (4) One sentence: what the boolean list cannot express.
**Deliverable:** `s07/t06-budget-not-token.md`: the table, the boolean line, the four dimensions with evidence, the sentence.
**Answer standard:** the five verbatim lines: `tools: Read, Bash` for analyst, brief-check, reviewer and tester — and `tools: Read, Write, Edit, Bash` for writer. The list is boolean. The four dimensions are named with the evidence, including the quote "at most 3 rounds". The sentence: a scope list cannot say how much, how fast, what is undoable, and who watches — that is a budget, not a token.

## Mission 7 — idea 7: asymmetric verbs
**Inputs:** the planted run `runs/2026-12-03-offer-page-planted-1/`, `checks/check_run.py`, the isolation and must-never columns of `factory/ROLES.md`.
**Do this:** (1) Run `python3 checks/check_run.py runs/2026-12-03-offer-page-planted-1` — it fails loud with the reason; copy that reason verbatim. Then run the same command with `--planted` — it passes, because the rejection itself was the right behavior. (2) Classify six factory verbs — three fail loud (a scripted check turns red), three fail silent (nothing turns red; only a rule or a human stands behind them): writing an old price into v1.md; writing a number not in numbers.md; writing the log by hand; the orchestrator approving its own gate; the tester trusting a file it did not run or open; editing `company/` directly. Back every loud verb with the check that goes red, and every silent verb with its ROLES.md line. (3) One sentence with the talk's rule.
**Deliverable:** `s07/t07-asymmetric-verbs.md`: the verbatim rejection, both command results, the 3+3 classification, the sentence.
**Answer standard:** the rejection names v1.md line 6, "2490", from prices/prices_us_2026-05.csv. Without `--planted` the command exits 1 (FAIL); with `--planted` it prints PASS. Loud: old price → check_old_refs; invented number → check_numbers; hand-written log → check_run rejects self-writing. Silent: approve its own gate · trust a file it did not run or open · edit company/ (each backed by its ROLES.md line). The sentence: give the agent the verbs that fail loud on a dashboard, and keep a human on the verbs that fail silent.

## Mission 10 — idea 10: the prompt is not a barrier — the door is
**Inputs:** `mcp/company_door.py` (read-only) and a terminal.
**Do this:** (1) Drive the door yourself — feed it three JSON-RPC calls on stdin: get_file `../CLAUDE.md`, get_file `prices/prices_us_2026-05.csv`, get_file `ghost_file.csv`. Copy the three refusal texts verbatim (strip the JSON wrapper). (2) Find the three line numbers in `company_door.py` where these decisions live. (3) Answer: could a polite prompt have obtained any of the three files? Why not — name what kind of code decides (deterministic), and where it lives (a trust domain the agent did not write and cannot edit). (4) One sentence: where prompt rules belong, and where the barrier lives.
**Deliverable:** `s07/t10-door-not-prompt.md`: the three verbatim refusals, the line numbers, the answer, the sentence.
**Answer standard:** the refusals: "the path is outside company/" · "is marked status=old" · "the file does not exist". The decisions live at lines 73, 75 and 83 of company_door.py. The answer: none — the decisions are deterministic code outside the agent's control. The sentence: prompt rules are one layer of defense in depth; the barrier lives outside the agent.

## Commands used from the repo
`/gate` (mission 3) and the session scorer `check_s07.py` — every mission is scored by it. The other missions measure saved files with scripts you ask for, so no other slash command is needed. The factory's planted-trap command `/run-planted` already ran when the archive was recorded: `runs/2026-12-03-offer-page-planted-1/` is its saved evidence (mission 7).

## Before you deliver
- Every mission has the file named above, in the `s07` folder.
- Every number comes out of a script you ran on the file — the scorer checks the numbers, not the effort.
- English only, USD only.
