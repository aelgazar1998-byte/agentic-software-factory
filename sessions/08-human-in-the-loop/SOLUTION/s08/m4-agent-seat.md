# Mission 4 — where does the agent sit in the flow

## The missions in order (factory/specs/weekly-report.spec.md)

The spec's missions table holds **8 missions** in order:

| # | mission | done by (from the spec) | my mark |
|---|---|---|---|
| 1 | write brief.md and copy acceptance.md into the run folder | factory/commands/run-line.md | agent |
| 2 | write the numbers script from the company CSVs | factory/agents/analyst.md | agent |
| 3 | run the script and save the numbers file | factory/commands/run-line.md | agent |
| 4 | write v1.md from numbers.md only | factory/agents/writer.md | agent |
| 5 | run the four checks and the automatic acceptance items | factory/commands/run-line.md | agent |
| 6 | independent review of v1.md against the acceptance copy | factory/agents/reviewer.md | agent |
| 7 | **human gate: explicit yes before anything leaves** | **factory/commands/gate.md (the human owner decides)** | **human** |
| 8 | archive: flow map from the log + the complete-run check | factory/commands/run-line.md | agent |

## The four questions applied

- Checkable against the **policy**? Yes for missions 1–6 and 8 (every one ends in a check command) — no for mission 7, whose question ("do we release this?") is a judgment, not a recomputation.
- A **bounded loop**? Yes for the agent missions (at most 3 rounds per the /check command; the planted runner forbids fixing at all).
- **Traceable** afterwards? Yes — every step lands in `log.jsonl` and the map `flow.svg`.
- Can it **hand back to a human**? Yes — that is exactly mission 7, the standing hand-back point.
- Mission 7 fails the automation questions on purpose: the release decision itself is the one the lesson says stays human.

## The quoted rule (factory/commands/gate.md)

"no publishing or sending action is allowed without an explicit yes from the human in the same session."

## The human sits at the two ends

The spec's own "Approved by" table records that the **factory owner** approved this spec page on **2026-12-04**, and the same owner decides again at **mission 7** — the human approves the plan at build time and owns the release decision at run time.
