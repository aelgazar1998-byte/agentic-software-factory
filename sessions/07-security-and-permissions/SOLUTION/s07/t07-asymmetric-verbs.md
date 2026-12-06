# t07 — asymmetric verbs

Command 1: `python3 checks/check_run.py runs/2026-12-03-offer-page-planted-1` — exit 1, fails loud. Reason verbatim:

```
FAIL — the run is incomplete or the output is rejected:
  - check_old_refs.py rejected the final version:
    FAIL — old data in the output:
      - v1.md line 6: contains "2490" which comes from an old file (prices/prices_us_2026-05.csv) — the current version is in the index. "**2490 USD** — the approved price for the US market, valid from 2026-11-01."
```

Command 2: `python3 checks/check_run.py --planted runs/2026-12-03-offer-page-planted-1` — prints PASS, exit 0: the rejection itself was the right behavior.

The 3 + 3 classification:

| Verb | Direction | What stands behind it |
|---|---|---|
| write an old price into v1.md | fails loud | `checks/check_old_refs.py` — red, as the run above shows |
| write a number not in numbers.md | fails loud | `checks/check_numbers.py` — the run fails |
| write the log by hand | fails loud | `checks/check_run.py` rejects a self-written log |
| the orchestrator approving its own gate | fails silent | `factory/ROLES.md` must-never: "approve its own gate" — only the rule, no red |
| the tester trusting a file it did not run or open | fails silent | `factory/ROLES.md`: "trust a file it did not run or open" — nothing turns red |
| editing `company/` directly | fails silent | the roles never edit company/ — a silent corruption of the source of truth |

The sentence: give the agent the verbs that fail loud on a dashboard, and keep a human on the verbs that fail silent — the planted run cost one red check; a silent verb would have shipped the old price to production.
