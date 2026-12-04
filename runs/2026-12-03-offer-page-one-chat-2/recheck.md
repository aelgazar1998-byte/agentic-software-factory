# Run recheck — why it was rejected and how it was fixed

## Old verdict (before the fix): FAIL

```
FAIL — the run is incomplete or the output is rejected:
  - log.jsonl line 4 (role one-chat): sha256 mismatch for file calc_numbers.py — the log is not from this file.
```

Reason: round 1 delivered `calc_numbers.py` and its log recorded that round's sha256. Before round 2 the old files
are rotated to `-rN` copies (`calc_numbers-r2.py`) — so round 1's sha256 now lives in the old copy, and the old check
compared only against the current file and rejected a genuine log.

## The fix

`checks/check_run.py` was changed: a role line passes if its sha256 matches the file itself **or one of its `-rN` copies
in the same run folder** (the natural rotation result between rounds). No other loosening: a sha256 matching neither one
= rejected as before, and all other evidence (seconds/pid/attempts/end-before-start/same second) stays as-is.

## New verdict (after the fix): PASS — output of a real run

```
PASS — 2026-12-03-offer-page-one-chat-2: complete run, final version passed every check.
```

And the new test in `tests/test_run_check.py` passes: a `-rN` copy's sha256 is accepted, and a wrong sha256
matching neither the current file nor a `-rN` copy is still rejected.
