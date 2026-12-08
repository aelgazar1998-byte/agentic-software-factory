# Session 11 — interfaces: structured outputs, examples, tool design and MCP

The full lesson text: your course page for session 11 (study notes + script). The hands-on exercise: `EXERCISE.md`.

The ideas, each with its place in the repo:

1. **Constrain, don't ask nicely** — "return JSON" in a prompt is a suggestion; the fix is a mechanical constraint on generation itself (`text.format` + `json_schema` + `"strict": true` on the Responses API). In the repo: the delivery contract in `runs/*/log.jsonl`, scored by a script, not by hope.
2. **Constrained decoding** — the schema becomes a grammar, and at every token step the breaking tokens are masked; the model literally cannot pick them. In the repo: `tools/mask_sim.py` — you replay the masking on a 42-token vocabulary.
3. **Schema rules** — `additionalProperties: false`, all fields required (nullable for optional), enums where values are limited. In the repo: `tools/check_orders.py` on the first 100 rows of `company/orders.csv`.
4. **Shape is not truth** — a valid JSON can hold a wrong number; truth needs the checks layer. In the repo: a doctored order row the schema passes, and the approved price in `company/prices_us.csv` that catches it.
5. **Errors compound** — one 99%-reliable step in a 12-delivery chain is ~88.6% for the chain. In the repo: the 12 log lines of `runs/2026-12-03-weekly-report-1/`.
6. **Examples and prompt structure** — examples steer harder than instructions, and the prompt is a 10-layer structure with a final reminder. In the repo: `factory/skills/weekly-report/SKILL.md`, mapped layer by layer.
7. **A tool is a contract** — between deterministic code and a non-deterministic agent: flat arguments, names for the agent, concise responses, errors that teach the next step. In the repo: `mcp/company_door.py` — 3 tools, one refused old file with a reason.
8. **Skills and MCP** — skills are folders of procedure (progressive disclosure), MCP is the adapter layer (host, client, server; tools/list; stateless spec). In the repo: `factory/skills/offer-page/` and the door you drive by hand with two JSON-RPC lines.

**The missions** (one deliverable file per mission in your `s11` folder): t01 asking nicely vs constraining · t02 the mask simulator · t03 schema, shape, truth · t04 prompt structure · t05 the tool contract · t06 errors are prompts · t07 skills are folders · t08 MCP by hand. Full steps: `EXERCISE.md`.

**To start:** make your `s11` folder next to the repo, do the missions in `EXERCISE.md`, then score yourself: `python3 sessions/11-interfaces-structured-outputs-mcp/check_s11.py <your s11 folder>` — it must print PASS on all eight.
