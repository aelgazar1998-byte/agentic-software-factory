# Mission 4 — logs, metrics, traces — from the factory's own log

Command run, from the repo root:

```
python3 sessions/14-reliability-operations-dark-factory/tools/run_telemetry.py runs/2026-12-03-weekly-report-1
```

Pasted output:

```
== events (structured logs) ==
events: 12 - every one has a name (who->to: what), a timestamp (start) and attributes (why, result, seconds, attempts, exit_code)

== metrics ==
duration histogram by role (seconds):
   analyst      242.96
   writer        95.07
   reviewer      76.43
   coordinator    0.38
   total        414.84 over 12 spans | mean 34.6 s per span
handoff counter (to whom): log 4, coordinator 3, analyst 2, writer 1, checks 1, human 1
retry counter (spans with attempts > 1): 0 - nothing is retrying yet; the day this leaves zero you know before a client says it

== trace ==
1 trace, 12 spans: the coordinator spans share pid 83103 (the root), the 3 work roles ran as child processes 9919, 40814, 83118
longest span: analyst 242.96 s (calc_numbers.py) - open this span first when the line feels slow

== the tokens rule (practice spans, PRACTICE DATA) ==
spans in the conversation: 10 under conversation id conv-01 (the id links the turns of one conversation)
summing input tokens across ALL spans: 3200 | root spans hold the turn aggregate: 1600 - the span sum is 2.0x (children repeat their share)
summing output tokens across ALL spans: 1400 | by root spans: 700
rule: what you aggregate (tokens, cost) goes to metrics - 1600 in / 700 out - never summed from spans
why is it slow? the turn-2 agent span holds 6 tool calls in 34.0 s; open the trace: the slowest child is 'shop tool' at 21.5 s of 34.0 s total
```

The three one-line answers:

- Logs answer "what happened" (12 structured events, each with a name, a timestamp and attributes); metrics answer "how much" (the duration histogram, the handoff counter, the retry counter); the trace answers "how" (1 trace, 12 spans, parent and child processes 9919, 40814, 83118 under the coordinator root pid 83103).
- The retry counter reads 0 today — no span ever needed a second attempt; it is the gauge that turns a slow degradation into a number you see before a client complains.
- The span to open first when the line feels slow is the analyst's: 242.96 s on calc_numbers.py — over half of the run's 414.84 s sits in that one span.

The sentence on the tokens rule: summing input tokens across all 10 practice spans gives 3,200 while the root spans hold the true 1,600 — the span sum is 2.0x because children repeat their share of the turn aggregate — so anything you aggregate (tokens, cost) goes to metrics (1,600 in / 700 out), never summed from spans.

The sentence on the attribute prefix: the practice spans carry `gen_ai.` attribute names (`gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`) from the GenAI semantic conventions — which the session flags as still marked Development, meaning they can change, so durable dashboards belong on a normalization layer, not on the raw names.
