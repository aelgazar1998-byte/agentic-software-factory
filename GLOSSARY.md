# GLOSSARY — 15 terms that repeat in every session

| Term | What it means in our words |
|---|---|
| The factory | This small company: agents hand work over in a fixed order, and every step is recorded |
| The coordinator | The main chat — it distributes work to the agents and receives it, and never writes the final output itself |
| Agent | A separate session with a clear job card: writer, analyst, or reviewer |
| Writer (writer) | The agent that writes the output and pulls facts from company files, not from its head |
| Analyst (analyst) | The agent that computes the numbers with a script — any number not from a file is forbidden |
| Independent reviewer (reviewer) | An agent that sees only the acceptance criteria and the output — and judges PASS or FAIL with no judgment calls |
| Acceptance criteria (acceptance) | Items written before the work and counted after it — a copy lives in every run folder |
| Production line | A repeating kind of work with a fixed description: inputs, steps, acceptance, delivery — like the `offer-page` line |
| brief | The task sheet written before the work: what is required verbatim, with no verbal additions |
| Check | A script that exits 0 or 1 with a readable reason — no judgment calls and no "almost ok" |
| Company door (company door) | A local MCP server that opens company/ files — and refuses any old file with the reason |
| The gate (gate) | A mandatory stop: nothing leaves the company without an explicit "yes" from the human |
| run | One saved run in a folder: brief → output → check → review → gate → log |
| log.jsonl | The delivery record: who, to, what, why, the result, the seconds — one JSON line per step |
| flow.svg | The drawing generated from the log: a box per role and an arrow per delivery — green passed, red rejected |
