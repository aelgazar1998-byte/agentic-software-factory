# m7 - the context budget of a real run, and smart truncation

## A) the whole company folder in one window / B) one run as a trace / C) the high-signal set

    $ python3 tools/context_cost.py

A) company/ - the whole folder in one context window:
   files: 25   bytes: 839687   ~tokens (bytes/4): 209921
B) one run as a trace - runs/2026-12-03-weekly-report-1:
   calc_numbers.py      9608 bytes
   flow.svg             7640 bytes
   brief.md             5226 bytes
   v1.md                4281 bytes
   log.jsonl            4159 bytes
   numbers.md           3814 bytes
   review-v1.md         3159 bytes
   acceptance.md        2981 bytes
   flow.mmd             2007 bytes
   auto-v1.txt          1898 bytes
   check-v1.txt          485 bytes
   gate.md               301 bytes
   files: 12   bytes: 45559   ~tokens: 11389
   log.jsonl holds 12 spans (one line per handoff)
C) the high-signal set of the run (acceptance.md, numbers.md, gate.md):
   bytes: 7096 of 45559 = 15.6% of the trace

## The run check

    $ python3 checks/check_run.py runs/2026-12-03-weekly-report-1

    PASS — 2026-12-03-weekly-report-1: complete run, final version passed every check.

    /opt/homebrew/Cellar/python@3.14/3.14.6/Frameworks/Python.framework/Versions/3.14/Resources/Python.app/Contents/MacOS/Python: can't open file '/Users/ahmed/Library/Application Support/Claude/scratch-workspaces/3f0e276b-2cf7-45d6-99c5-e05cc3153828/301796b9-7a80-4c9f-8fdd-9029a088ab70/scratch-2026-11-29-d20afb/business-factory/python3': [Errno 2] No such file or directory

## The two columns for the run's 12 files

Must survive a compaction summary (the high-signal set, 15.6% of the trace):
acceptance.md, numbers.md, gate.md.
Tool-result bodies that clearing would drop (while keeping the knowledge that
the call happened: which tool, which arguments): calc_numbers.py, flow.svg,
brief.md, v1.md, log.jsonl, review-v1.md, flow.mmd, auto-v1.txt, check-v1.txt.

## Smart truncation of the practice trace

    $ python3 tools/compact.py data/long_trace.log

file: data/long_trace.log
chars total: 6554
kept in context (head 100 + tail 100): 200 chars = 3.1%
stored outside (id: long_trace.log.mid): 6354 chars
round trip head + middle + tail == original: True

The session-rule sentence: still working the same feature and the window is
filling - compact (the context is still useful for this feature); the feature
is done and the next task starts - clear (no memory of the old work).

