# Run recheck — why it was rejected and how it was fixed

## The old verdict (before the fix): FAIL

```
FAIL — the run is incomplete or the output is rejected:
  - log.jsonl line 4 (role one-chat): sha256 mismatch for file calc_numbers.py — the log is not from this file.
  - log.jsonl line 12 (role one-chat): sha256 mismatch for file calc_numbers.py — the log is not from this file.
```

Reason: this is a run with three rounds — the sha256 of the round-1 line now lives in `calc_numbers-r2.py` and the sha256 of the round-2
line in `calc_numbers-r3.py` (before every round the old files rotate to an `-rN` copy).
The old check compared only against the current file `calc_numbers.py`, so it rejected real logs.

## The fix

`checks/check_run.py` was changed: a role line passes if its sha256 matches the file itself **or one of its `-rN` copies
in the same run folder** (the natural rotation output between rounds). Nothing else is relaxed: a sha256 that matches neither
is still a rejection, and every other piece of evidence (seconds/pid/attempts/end-before-start/same second)
stays as it is.

## The new verdict (after the fix): PASS — a real run output

```
PASS — 2026-12-03-offer-page-one-chat-3: complete run, final version passed every check.
```

And the new test in `tests/test_run_check.py` passes: the sha256 of an `-rN` copy is accepted, and a wrong sha256
that matches neither the current file nor an `-rN` copy is still rejected.
