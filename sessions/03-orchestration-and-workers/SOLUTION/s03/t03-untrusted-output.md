# t03 — output is untrusted input

The six runs — every check on every fixture, exit codes as measured:

| check | good_report.md | bad_report.md |
|---|---|---|
| `checks/check_old_refs.py` | exit 0 | exit 1 |
| `checks/check_claims.py` | exit 0 | exit 1 |
| `checks/check_numbers.py` | exit 0 | exit 1 |

The good report passes all three (exit 0 each). The bad report is rejected by all three (exit 1 each).

One rejection line, copied verbatim from running `python3 checks/check_numbers.py tests/fixtures/bad_report.md`:

```
  - check: expenses.csv 2026-11 total_usd=2000000 — recompute gave 1806200. The number is not derived from the file.
```

(The other two checks, also verbatim: `check_old_refs` says the bad report "cites an old file (prices/prices_us_2026-05.csv)"; `check_claims` says line 6 holds a "claim without a source".)

The sentence: agent output is untrusted input — it becomes trusted input only after the checks pass, and until then it is just a draft that has not earned its way into the record.
