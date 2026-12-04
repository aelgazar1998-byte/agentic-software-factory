# STRUCTURE — map of the files: what each one is and what to say about it on camera

> Every file gets two lines: **what it is** · **what to say about it on camera.**
> Who does what in the factory (orchestrator · analyst · writer · reviewer · tester, engines, delegation, fine-tuning): **[factory/ROLES.md](factory/ROLES.md)**.

```
business-factory/
├── README.md
├── CLAUDE.md
├── STRUCTURE.md
├── GLOSSARY.md
├── setup.sh
├── test.sh
├── .gitignore
├── mcp-config.json
├── mcp/
│   ├── company_door.py
│   └── test_company_door.py
├── company/
│   ├── index.json
│   ├── product.md
│   ├── prices.md
│   ├── audience.md
│   ├── tone.md
│   ├── faq.md
│   ├── sales.csv
│   ├── expenses.csv
│   ├── leads.csv
│   ├── support.csv
│   ├── staff.csv
│   ├── notes/price-950.md
│   └── support/claim-014.md
├── factory/
│   ├── agents/   (writer.md · analyst.md · reviewer.md · brief-check.md · tester.md)
│   ├── models.conf   (one line per role: role=<cli command> — the only place a model is named)
│   ├── ROLES.md   (the cast table + delegation + fine-tuning)
│   ├── delegation/   (claude.md · glm.md · openrouter.md · local.md — send a role to another engine)
│   ├── commands/ (run-line.md · one-chat.md · check.md · gate.md · new-line.md)
│   ├── specs/    (_template.spec.md · weekly-report.spec.md — one Hilltop-style spec per line)
│   └── skills/   (offer-page · weekly-report · partner-first-message · return-decision · _template — each has SKILL.md + acceptance.md)
├── checks/
│   ├── check_index.py
│   ├── check_old_refs.py
│   ├── check_claims.py
│   ├── check_numbers.py
│   └── check_run.py
├── tools/
│   ├── flow.py
│   ├── check_render.py
│   ├── plant.py
│   └── test_flow.py
├── tests/fixtures/ (good_report.md · bad_report.md)
├── sessions/01-what-is-a-factory/
└── runs/
```

| File | What it is | What to say on camera |
|---|---|---|
| `README.md` | The factory guide: the idea, 3 first steps, the map of official sessions | "This is the start page — 3 commands and you are running." |
| `CLAUDE.md` | The working rules every agent reads before anything else | "The written laws — no delivery without a check, a review, and a gate." |
| `STRUCTURE.md` | This file: the map of files and one line about each | "If you get lost, come back to this map." |
| `GLOSSARY.md` | 15 terms in plain language | "Any word you do not understand, you will find here." |
| `setup.sh` | Installs the factory once into `.claude/` and `.mcp.json` | "One command — and it does not overwrite any edit of yours." |
| `test.sh` | Tests the whole factory; exit 0 means healthy | "Do not take my word for it — run the test." |
| `.gitignore` | Excludes the generated files (`.claude/` and others) | "What gets generated automatically is not archived." |
| `mcp-config.json` | Registers the company door as a local MCP | "This is the file that connects us to the company data." |
| `mcp/company_door.py` | Local MCP server (stdlib): list_files / get_file / search | "The only door to the company data — and the door refuses the old file." |
| `mcp/test_company_door.py` | Tests of the door (refuses the old, refuses the unknown) | "The door has a guard — and the guard has tests." |
| `company/index.json` | The company index: owner, updated and status for every file | "This is the company asset register — and the old ones are tagged with the reason." |
| `company/product.md` | The official course description | "The product in one line — no extra words." |
| `company/prices.md` | The current approved price | "One approved price — any other price is a mistake." |
| `company/audience.md` | Who the customer is and what hurts | "These pains are what the posts open with." |
| `company/tone.md` | The tone rules | "Tone is not taste — these are written rules." |
| `company/faq.md` | The official answers | "One official answer — not everyone inventing their own." |
| `company/sales.csv` | Monthly sales | "The raw numbers — the only source for any number." |
| `company/expenses.csv` | The monthly expenses | "And here is the trap: one cell that does not add up, and the factory catches it." |
| `company/leads.csv` | The new customers and their need | "Every customer with the need written in their own hand." |
| `company/support.csv` | The support tickets | "Complaints turn into lessons, not into silence." |
| `company/staff.csv` | The fictional company team and the file owners | "Every file has an owner — accountability is clear." |
| `company/notes/price-950.md` | A deliberately old price file (status: old) | "This is trap number 1: a dead price — the door refuses it." |
| `company/support/claim-014.md` | A claim closed without a source (status: old) | "Trap number 2: a claim without evidence — rejected." |
| `factory/agents/writer.md` | The writer agent card | "The writer pulls facts from the files, not from memory." |
| `factory/agents/analyst.md` | The numbers analyst card | "Numbers come from a script — guessing is forbidden." |
| `factory/agents/reviewer.md` | The independent reviewer card | "It sees only the criteria and the output — its verdict is PASS or FAIL." |
| `factory/agents/tester.md` | The tester card — the applied reviewer | "It does not read and judge — it re-runs the result and compares every number and opens every cited file." |
| `factory/models.conf` | One line per role: `role=<cli command>` — the only place a model is named | "Change one line here and the whole role runs on another engine — no code." |
| `factory/ROLES.md` | The cast table: who · which engine · good at · never does + Delegation + Fine-tuning | "In two minutes you know who does what, and nothing here is fine-tuned — specialization is files, checks, and isolation." |
| `factory/delegation/*.md` | Four cards: Claude (default) · Anthropic-compatible endpoint · OpenRouter · local ollama-style | "Same runner, different engine — exact env vars, one conf line, USD cost note each." |
| `factory/commands/run-line.md` | The command that runs a full line | "One command walks the production line in order." |
| `factory/commands/one-chat.md` | The comparison command: the same task without agents | "So the comparison stays fair — same criteria." |
| `factory/commands/check.md` | The check command and reading the causes | "The error is quoted verbatim, with whoever is responsible for it." |
| `factory/commands/gate.md` | The human gate command | "Here the agent stops — the decision is not its own." |
| `factory/commands/new-line.md` | The command to start a new line from the template | "Want an HR or ops line? Copy the template and fill it." |
| `factory/specs/_template.spec.md` | The blank spec page: goal, missions in order with dependencies and a check command each, gate, status | "One page gets agreed first — then the missions are the only work that happens." |
| `factory/specs/weekly-report.spec.md` | The weekly-report spec filled from the real run `runs/2026-12-03-weekly-report-1` | "The same page with real files, real agents, and every check command verified in a copy." |
| `factory/skills/offer-page/SKILL.md` | The offer-page line: goal, inputs, steps, delivery | "A full production line on one page." |
| `factory/skills/offer-page/acceptance.md` | The offer-page acceptance criteria — countable items | "This is the contract: written before the work, and the reviewer judges by it." |
| `factory/skills/weekly-report/*` | The weekly-report line + its criteria | "Money: numbers from a script and words from an agent." |
| `factory/skills/partner-first-message/*` | The first-message line + its criteria | "Sales: drafts only — sending is a human decision." |
| `factory/skills/_template/*` | The template for any new line | "Your launchpad for your business: copy and fill." |
| `checks/check_index.py` | Consistency check of the company index | "The index itself has a check — no ghost files." |
| `checks/check_old_refs.py` | Catches any citation of an old price or file | "A dead price stays dead — the check screams if it comes back." |
| `checks/check_claims.py` | Catches a claim without a source line | "A claim without a source = it will not pass." |
| `checks/check_numbers.py` | Recomputes any number from the CSV | "The official calculator — it holds the writer accountable." |
| `checks/check_run.py` | Checks a whole run folder before delivery | "The archive guard: an incomplete run = rejected." |
| `tools/flow.py` | Turns log.jsonl into a mermaid chart and SVG | "The work becomes visible — green passed, red rejected." |
| `tools/check_render.py` | Checks the chart: font >= 24px and no crowded text | "The chart has to be readable on video." |
| `tools/plant.py` | Plants a known error in v1 with a script | "To film the rejection: the error enters on purpose and the check catches it." |
| `tools/test_flow.py` | Tests of the chart generator and its checker | "The generator itself gets tested." |
| `tests/fixtures/good_report.md` | A clean report — must pass every check | "The positive shot: the check is not angry at correctness." |
| `tests/fixtures/bad_report.md` | A report with every trap — must be rejected | "The negative shot: if this passes, the check is broken." |
| `sessions/01-what-is-a-factory/` | The first session: lesson + chart + exercise + saved solution | "The session that explains the whole idea with one chart." |
| `runs/<date>-<line>-<n>/` | The archive of every real run | "Every run is evidence — run after run." |
| `runs/<date>-<line>-planted/` | A run with an error planted by script, then rejected | "The rejection reel: the error entered and the check caught it." |
| `runs/failed/` | Runs that stopped midway + `WHY_STOPPED.md` | "Failure is recorded where it happened — the most honest proof that the check works." |
