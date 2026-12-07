# t04 — choose by the problem, not by a leaderboard (idea 12)

Count the roles the factory actually has (the problem first — who needs what):

```
$ grep -c '^[a-z-]*=' factory/models.conf
5
```

The five roles: analyst, writer, brief-check, reviewer, tester.

## The decision table (every cell comes from a repo file, not from a benchmark)

| Role | The task it actually does | Tier per factory/agents/routing.md | Engine rule the repo sets |
|---|---|---|---|
| analyst | pull numbers from company/ CSVs via a script | easy -> cheap tier | set in factory/models.conf; the local card says try the mechanical roles first |
| brief-check | find ambiguity in a brief | easy -> cheap tier | same; a local engine is fine for it too |
| writer | prose built strictly on numbers.md + acceptance.md | medium -> mid tier (a draft with ready numbers) | must pass the checks; a weak engine fails in rounds and log.jsonl measures it |
| reviewer | judge output item by item against acceptance.md | medium -> mid tier, but independence rules | must differ from writer — one model must not review its own work |
| tester | re-run the result, compare every number | medium -> mid tier | its own process and a fresh repo copy |

## The three repo rules that beat any leaderboard

1. Independence: the reviewer **must differ from writer** (factory/ROLES.md). A model that
   reviews its own work is not a review — no benchmark score fixes that.
2. The money rule (factory/agents/routing.md): any money or refund above **3,000 USD**
   goes to the strong tier and a human follows up — whatever the classification says.
3. Failure promotion: any check fails and **the work moves up one tier** and is redone
   there. Quality is enforced by the checks, not by a rank on a chart.

## The local option, priced honestly

factory/delegation/local.md: a local engine costs **$0 per token** but is slower and
sits below the hosted mid tier — expect more FAIL rounds, each logged. That is exactly
the "try it on your real task" standard: the factory measures the trade-off in log.jsonl
instead of trusting a leaderboard. Nothing in this repo is fine-tuned (factory/ROLES.md) —
behavior comes from the agent file, the skill, the tool limits and the isolation.
