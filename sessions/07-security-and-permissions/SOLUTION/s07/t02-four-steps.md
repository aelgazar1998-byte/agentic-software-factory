# t02 — the four governance steps on a real log

Script output (the log is `runs/2026-12-03-weekly-report-1/log.jsonl`):

```
12 lines | 4 who values | 4 pids | 7 passed, 4 sent, 1 waiting | coordinator pid 83103
```

The four steps mapped to the log:

| Step | In this log |
|---|---|
| connect (one gateway) | one coordinator process talks to checks, log and human — pid 83103; the gate line goes `coordinator -> human` |
| identity | the `who` field — a named role on every line (4 distinct values), each worker with its own pid |
| decide | the `result` field on every line: 7 passed, 4 sent, 1 waiting (the gate waits for the human) |
| log | written during the run, not after: every line carries start/end timestamps and a sha256 of what was handed over |

The sentence: in the April incident there was no identity on the request, no policy, no approval and no log — all four steps missing, which is why the wipe ran in about 10 seconds.
