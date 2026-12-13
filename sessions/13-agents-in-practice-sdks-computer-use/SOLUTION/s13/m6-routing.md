# Mission 6 — route by tier, and the bill of a run

## The tool output (pasted)

```
$ python3 sessions/13-agents-in-practice-sdks-computer-use/tools/route_cost.py runs/2026-12-03-weekly-report-1
== routing.md - difficulty -> tier ==
easy   -> cheap tier   (summarizing, classifying, converting one format to another, pulling a number from a file)
medium -> mid tier     (analysis, prioritization, a draft with ready numbers)
hard   -> strong tier  (a decision involving money, an obligation, or policy)
money rule: Any money or refund above 3,000 USD → strong tier + a human follows up on the decision, whatever the classification.

== roles -> tier (factory/models.conf; names live only there) ==
analyst -> cheap tier
writer -> mid tier
brief-check -> cheap tier
reviewer -> strong tier
tester -> mid tier
independence rule: present

== measured cost of one run (runs/2026-12-03-weekly-report-1) ==
analyst 242.96s | writer 95.07s | reviewer 76.43s | total 414.46s
the strong tier took 18.4% of the measured role seconds (76.43 of 414.46)
and it is the only role the conf must keep different from the writer.
```

## The answers

- **The routing table applied to this repo's five roles:** analyst and brief-check are
  easy work (pull a number from a file, check the brief) so they run on the cheap tier;
  writer and tester are medium (a draft with ready numbers, a re-run and compare) so
  they run on the mid tier; the reviewer is the judgment call on the final output so it
  runs on the strong tier — the minimum tier that passes acceptance, exactly the rule
  routing.md states.
- **The money rule applied to the return-decision line:** a refund decision involving
  more than 3,000 USD goes to the strong tier and a human follows up on the decision —
  which is why that line exists as its own production line with a gate, instead of being
  a step inside another line.
- **The bill:** the measured run cost 414.46 role seconds; the strong tier took 18.4%
  of them (76.43 of 414.46). The session's rule "default to the scheduled and cheap,
  treat the constant expensive check as the exception" is visible here: this factory
  spawns each role once per run (cron-shaped, one call, no polling) and spends the
  strong tier only where a judgment is bought — it does not keep the strong tier
  looping as a heartbeat over work the cheap tier already answers.

## The sentence

Route by difficulty: the cheapest tier that passes acceptance for the frequent
mechanical work, the strong tier only for the judgment calls — and never a paid
strong-tier heartbeat on a job a scheduled cheap run already covers.
