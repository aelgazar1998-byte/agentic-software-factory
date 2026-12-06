# t04 — limited or unlimited: who pays for what

Classification of the factory roles (engine read from `factory/models.conf`, tiers from `factory/agents/routing.md`):

| Role | Task type | Tier |
|---|---|---|
| orchestrator | unlimited — planning and judgment keep gaining from a stronger engine | the session itself (not spawned) |
| analyst | limited — routine: numbers from CSVs by script; more intelligence buys nothing | cheap tier |
| brief-check | limited — routine: ambiguity check on one paper | cheap tier |
| writer | medium — a draft with ready numbers, one step above routine | mid tier |
| reviewer | unlimited — judgment: PASS or FAIL on acceptance items | strong tier |
| tester | medium — re-runs and compares, one step above routine | mid tier |

Money rule, verbatim from `factory/agents/routing.md`:

> Any money or refund above 3,000 USD → strong tier + a human follows up on the decision, whatever the classification.

Independence rule, verbatim from the reviewer row of `factory/ROLES.md` (the engine name itself lives in `factory/models.conf` — the repo keeps model names out of the teaching files):

> (**must differ from writer** — one model must not review its own work)

So the ceiling rule holds: the reviewer sits on the strong tier while the routine roles stay on the cheap tier — the strong lead sets the ceiling, the cheap workers set the price.
