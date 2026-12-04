# recheck — fixing the check_policy crash after the correct FAIL (2026-12-04)

The run is kept as-is — check-v1.txt is frozen evidence and was not touched. This is only a re-run after the fix.

## 1) The old — what was captured in check-v1.txt

The check caught the wrong decision and the rejection line was correct, then the code crashed:

```
$ python3 checks/check_policy.py v1.md
exit=1
FAIL — decisions violate policy:
  - v1.md line 46: approve decision without a ticket number — decision without evidence.
FAIL — policy has a problem:
Traceback (most recent call last):
  File "<repo>/checks/check_policy.py", line 117, in <module>
    sys.exit(main())
  File "<repo>/checks/check_policy.py", line 109, in main
    for p in problems:
TypeError: 'int' object is not iterable
```

## 2) The cause and the fix

- `scan_output` used to print the FAIL on its own and return a **number** (0/1), and `main` passed the exit
  number around as if it were a problem list — so the line `for p in problems:` (line 109) tried to iterate an `int` → TypeError.
- The fix: `scan_output` now returns `(number of decision lines, problem list)` without printing,
  and all printing and exiting moved into `main` (file mode and `--company` mode the same way).
  The PASS/FAIL texts are unchanged — no change to the output shape or to the verdict.

## 3) The new — real output after the fix (same file, same invocation)

```
$ python3 ../../checks/check_policy.py v1.md
FAIL — decisions violate policy:
  - v1.md line 46: approve decision without a ticket number — decision without evidence.
exit=1
```

A clean exit 1: only the correct rejection, no Traceback and no extra "policy has a problem" line.
A new test pins this down: `tests/test_policy_check.py` (a wrong-decision file → exit 1 without a Traceback ·
a clean reject decision → exit 0 · `--company` still rejects the promise against policy with the same cleanliness).
