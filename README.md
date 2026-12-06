# Business factory — business-factory

This is a **fictional company named Atlas Home** + a **content factory that actually runs** inside Claude Code.
The idea the whole course is built on: instead of one chat doing everything by hand, every work line = **a coordinator distributing to agents, automated checks, an independent reviewer, and a human gate**. The result: no invented number, no claim without a source, and nothing leaves without your approval.

Start from **factory/specs/weekly-report.spec.md** — the one-page spec (goal, missions in order, who does each mission, what it hands over, and how "done" is checked) that the team agrees on before any mission runs.

## Start here — from clone to your own factory

- **Fresh clone?** Say **"setup"** to your main agent — the setup skill (`skills/setup/SKILL.md`) inventories your tools, grills you one question at a time, and applies your choices with `python3 tools/gpmax_setup.py apply`. It never touches a key's value — you type those into `.env` yourself.
- **The manifest:** [gpmax.json](gpmax.json) — every harness this repo can drive, every role and which role must differ from which, the env contract, the smoke test.
- **The whole path after setup:** [PLAYBOOK.md](PLAYBOOK.md) — first run on the practice company, read the evidence, swap `company/` for your data, build your own line, run it dark on a schedule, keep a human gate.
- **Any agent CLI (Codex, Antigravity, OpenCode, Cursor, …):** [AGENTS.md](AGENTS.md) is your entry point.

**Who does what?** [factory/ROLES.md](factory/ROLES.md) — the cast table: orchestrator · analyst · writer · reviewer · tester, which engine each runs, what each is good at, what each must never do, how to send a role to another engine ([factory/delegation/](factory/delegation)), and whether anything is fine-tuned (no). The command per role lives in one place: `factory/models.conf`.

## Start in 3 steps

```bash
# 1) install the factory (once — it copies factory/ into .claude/ and mcp-config.json into .mcp.json)
./setup.sh

# 2) open Claude Code in the folder and try the offer-page line
#    (needs an interactive terminal with a TTY — in a non-interactive shell this command waits forever; use it inside the Claude Code UI)
claude "/run-line offer-page"

# 3) look at what happened: the deliveries map + the gate
open sessions/01-what-is-a-factory/flow.svg
cat runs/*/gate.md
```

### Make sure the company door (MCP) is connected

`./setup.sh` puts `.mcp.json` at the project root — that is the file Claude Code reads local servers from. After you open Claude Code in the folder, run:

```bash
claude mcp list
# It should show: company_door … connected ✓
# (needs an interactive terminal with a TTY — in a non-interactive shell it hangs on "Checking MCP server health…"; the python test below works anywhere)

# A quick test straight from the terminal:
python3 mcp/test_company_door.py
```

## Training data (`tools/make_company.py`)

`python3 tools/make_company.py` generates the practice dataset for the course ("hand over" step 1 in the lessons): it **rewrites `company/` with generated training data and planted problems** (`planted problems: …` are deliberate mistakes the checks are supposed to catch) and prints `generated the full company/ (401 products, 6000 orders, 1800 customers, 120 employees) + answers.json.` Note: this command regenerates `company/` in place — run it on a **copy** of the repo, not the original (the lessons tell you to `cp -Rp` first for exactly this reason).

## Results and a full example

- **[RESULTS.md](RESULTS.md)** — a table per real run (rounds · seconds per role · reviewer and self-review verdicts · the last check) + before/after the brief fix + who caught the planted error + a comparison summary of separate roles vs one-chat + the reviewer's literal rejection words. Generated with `python3 tools/results.py` — no number is hand-written.
- **[EXAMPLE.md](EXAMPLE.md)** — one run from the brief to the gate file by file: the brief, the numbers, the v1 rejection in the reviewer's words, the diff to v2, and the gate.
- **[FALLBACK.md](FALLBACK.md)** — for every live session step: the live command, and the saved files to open if the connection drops (in `sessions/01-what-is-a-factory/outputs/`).

## The map of the whole factory

```mermaid
flowchart LR
    H([The human]) -->|task| M[The coordinator<br>the main chat]
    M -->|acceptance.md + brief.md| W[writer<br>the writer]
    M -->|CSV files| A[analyst<br>the numbers analyst]
    W -->|v1.md| C{checks<br>automated checks}
    C -->|passed| R[reviewer<br>independent reviewer]
    R -->|PASS| T[tester<br>runs the result for real]
    C -->|rejected| W
    T -->|PASS| G{gate<br>human gate}
    T -->|FAIL| W
    R -->|FAIL| W
    G -->|explicit yes| OUT([output that leaves])
    M -.->|log.jsonl<br>every delivery logged| LOG[flow.svg<br>the line map]
    CP[company/<br>Atlas Home data] -->|MCP: company_door| W
    CP --> A
```

## The factory parts

| Part | Where | What it does |
|---|---|---|
| Company data | `company/` | products, prices, audience, tone + CSV sales/expenses/customers/support/team — every file has an owner and a status, and the old one **is refused with the reason** |
| Company door | `mcp/company_door.py` | Local MCP: `list_files` / `get_file` / `search` — it will not open an old file or a file missing from the index |
| The agents | `factory/agents/` | writer (writes) · analyst (numbers via a script) · reviewer (independent review PASS/FAIL) · tester (re-runs the result and checks every number and every cited file) |
| The roles and models | `factory/ROLES.md` + `factory/models.conf` | The cast table (who · which engine · good at · never does) + the one place a role's command is set — change one line, no code |
| Delegation cards | `factory/delegation/` | Send a role to another engine: Claude (default) · an Anthropic-compatible endpoint · OpenRouter · a local ollama-style server — exact env vars and commands |
| Acceptance criteria | `factory/skills/<line>/acceptance.md` | Items written **before the work** and counted after it — a copy lives in every run folder, and the reviewer judges item by item with them |
| Production lines | `factory/skills/` | A full line: inputs + steps + acceptance + delivery. Ready: `offer-page` · `weekly-report` · `partner-first-message` · `return-decision` + the `_template` |
| Commands | `factory/commands/` | `/run-line` run a line · `/one-chat` the comparison without agents · `/check` check · `/gate` gate · `/new-line` a new line |
| The checks | `checks/` | Scripts exiting 0/1 with readable reasons: an old price, a claim without a source, a cell that does not sum |
| The run archive | `runs/` | Every run: brief → v1 → check → review → gate → log.jsonl → flow.svg. It holds `runs/first-fail/` with a `README.md` telling our first real failure — the failure is recorded, not deleted — and runs named `planted`: a script plants a known error so we watch the rejection happen |
| The drawing | `tools/flow.py` | Turns log.jsonl into a map: green = passed, red = rejected. And `check_render.py` checks the drawing is readable (font ≥ 24px, no crowded text) |
| Sessions | `sessions/` | Each session: a lesson + a drawing + an exercise on your business + a saved solution from a real run |
| Glossary | `GLOSSARY.md` | 15 terms — used in every session |

## Session map (official course titles from COURSE_MAP)

| # | Session |
|---|---|
| 1 | What a factory is and why it fails |
| 2 | Brief and acceptance criteria |
| 3 | Orchestration and workers |
| 4 | Context, memory, skills |
| 5 | Cost and tokens |
| 6 | QC and evals |
| 7 | Security and permissions |
| 8 | Human in the loop and operations |
| 9 | Business and marketing strategy |
| 10 | Marketing intelligence |
| 11 | Performance and media buying |
| 12 | Creative production |
| 13 | Organic, social, personal brand |
| 14 | SEO and AI search |
| 15 | Growth: funnels, CRO, offers |
| 16 | Retention: CRM, email, WhatsApp |
| 17 | Analytics, measurement, reporting |
| 18 | BD, sales, partnerships |
| 19 | Customer service and community |
| 20 | Operations, finance, HR, manager decisions |
| 21 | Capstone: one factory for a whole business |

(Sessions 1–8 explain the engine with business examples. Sessions 9–20 each build a production line: inputs, steps, an acceptance check, human approval, what stays manual, and a failure case. Session 21 = a full factory project for your business.)

## Quick questions

- **Is this data real?** No — Atlas Home is a company invented entirely for training, and every file says so.
- **Can I run a line on my business?** Copy the `company/` folder and fill it with your data, then `/new-line`.
- **What stops an agent from bluffing?** The checks + an independent reviewer that sees only the criteria and the output (not the writer's notes) + a human gate before any exit.
- **Can one chat do the same work?** Try it yourself: `/one-chat offer-page` — the same acceptance criteria, no agents. The measured result is in `RESULTS.md`, the session map is in `sessions/01-what-is-a-factory/LESSON.md`, and the exercise is in `sessions/01-what-is-a-factory/EXERCISE.md`.
