# t05 — one loop, named owners

Source: `runs/2026-12-03-weekly-report-1/log.jsonl` — 12 log lines, 8 of them real handoffs (`to` is not `log`).

The handoff table (line number, who → to, what):

| log line | who → to | what |
|---|---|---|
| 2 | coordinator → writer | acceptance.md |
| 3 | coordinator → analyst | brief.md |
| 4 | analyst → coordinator | calc_numbers.py |
| 5 | coordinator → analyst | numbers.md |
| 6 | writer → coordinator | v1.md |
| 7 | coordinator → checks | check-v1.txt |
| 9 | reviewer → coordinator | review-v1.md |
| 10 | coordinator → human | gate.md |

The other 4 log lines (1, 8, 11, 12) go `to: log` — mode, auto-v1.txt, flow.mmd, check_run. They are record entries, not handoffs of work.

Distinct `who` values (4): coordinator, analyst, writer, reviewer.

Order answers, with line numbers as proof:

1. **The analyst finishes before the writer starts — yes.** The analyst's deliveries are lines 3–5 (brief in, calc_numbers.py + numbers.md out); the writer's first appearance is line 6 delivering v1.md. Line 5 comes before line 6.
2. **After the gate handoff no real handoff comes — correct.** The gate handoff is line 10, coordinator → human (gate.md). Lines 11–12 after it go `to: log` (flow.mmd, check_run) — only log entries, no real work handoff; nothing after the gate changes the work.
