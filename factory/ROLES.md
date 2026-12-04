# ROLES — who does what, with which engine, and how to change it

One page, two minutes: the cast of the factory, the engine each role runs, where to change it, how to hand a role to a different engine, and whether anything here is fine-tuned.

**The one place a role's engine is set: `factory/models.conf`** — one line per role (`role=<cli command>`). Change one line, the next run uses it. Agent cards mirror their line in `model:` frontmatter (documentation — the file wins).

## The cast

| Role | Agent file | Model (read from models.conf) | Good at | Must never do | Isolation |
|---|---|---|---|---|---|
| **orchestrator** | the Claude Code session itself · runs `factory/commands/run-line.md` | pick with `/model` — it is not spawned, so it has no line in models.conf | planning, writing briefs, running the runner, reading results, judging the gate | write the final output itself, edit `company/`, approve its own gate, write the log by hand | the main chat — it only executes `python3 tools/run_line.py <line>` and reads what happened |
| **analyst** | `factory/agents/analyst.md` | `haiku` — `analyst=claude -p --model haiku` | turning `company/` CSVs into numbers via a script (`calc_numbers.py` → `numbers.md`) | invent or estimate a number, hand-sum a column | its own `claude -p` process; prompt = the brief only |
| **writer** | `factory/agents/writer.md` | `sonnet` — `writer=claude -p --model sonnet` | prose built strictly on `numbers.md` + `acceptance.md`, every claim with a `Source:` line | use a number that is not in numbers.md, write without acceptance.md | its own process; gets brief + numbers + acceptance — never the review |
| **brief-check** | `factory/agents/brief-check.md` | `haiku` — `brief-check=claude -p --model haiku` | finding ambiguity and contradictions in a brief before any work starts | fix the brief or choose on the owner's behalf | its own process when run (the runner does not spawn it inside a line — the orchestrator runs it on a draft brief and fixes the brief before starting); reads the brief only |
| **reviewer** | `factory/agents/reviewer.md` | `opus` — `reviewer=claude -p --model opus` (**must differ from writer** — one model must not review its own work) | judging the output item by item against `acceptance.md`, verdict = PASS or FAIL | see the brief or the writer's notes, edit any file | its own process **and** a fresh temp folder holding exactly two files (output + acceptance.md); the prompt carries file names only, no paths |
| **tester** | `factory/agents/tester.md` | `sonnet` — `tester=claude -p --model sonnet` | the applied reviewer: **runs the result for real** — re-runs `calc_numbers.py`, compares every number with the fresh `numbers.md`, opens every repo path the output cites | trust a file it did not run or open, edit anything but its test file | its own process **and** a fresh temp copy of the repo (`company/` + the run folder); it writes `runs/<run>/test-vN.md`, last line PASS or FAIL — a FAIL starts a new round exactly like a reviewer FAIL |

How a role is invoked: `python3 tools/run_line.py <line>` resolves each role's command in this order —
env `RUN_CLI_<ROLE>` (dash → underscore, upper case, e.g. `RUN_CLI_WRITER`) → env `RUN_CLI` (all roles at once, backward compatible) → `factory/models.conf` → the built-in fallback `claude -p`.
Every `log.jsonl` line records the resolved command in its `cli` field — the archive says which engine did what.

## Delegation — hand a role to a different engine

Same runner, same checks, same evidence — only the engine behind the role changes. Four cards, each with the exact env or models.conf line:

- [factory/delegation/claude.md](delegation/claude.md) — the default (Claude Code CLI, as above).
- [factory/delegation/glm.md](delegation/glm.md) — GLM through an Anthropic-compatible endpoint.
- [factory/delegation/openrouter.md](delegation/openrouter.md) — any OpenRouter model, pay per token.
- [factory/delegation/local.md](delegation/local.md) — a local engine (ollama-style), zero API cost.

## Fine-tuning

Plainly: **no model in this repo is fine-tuned.** Every role is an off-the-shelf model specialized by four things: its **agent file** (factory/agents/*.md — the instructions), its **skill** (factory/skills/<line>/ — the line's steps and acceptance), its **tool limits** (the `tools:` line in the card), and its **isolation** (a separate process, and for reviewer/tester a separate folder or repo copy). Nothing is trained; behavior comes from prompts + code that checks the output.

When fine-tuning becomes worth it: one narrow, high-volume task (same input shape every time), measured quality below target with 500+ **checked** examples (real inputs + verified outputs, not raw history), and a cost per call that a smaller tuned model would cut. Until all four hold, edit the agent file — it is faster, cheaper and reversible. If you ever do tune: it plugs in as **one models.conf line** (`writer=claude -p --model ft:my-org/my-writer-v1` or any CLI that serves it), and the rest of the factory does not change.

Related: `factory/agents/routing.md` — which tier a task class deserves (easy/medium/hard) and the money rule that forces a human.
