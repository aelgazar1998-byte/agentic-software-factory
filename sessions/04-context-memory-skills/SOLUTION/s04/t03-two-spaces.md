# Mission 3 — two places for the computing

Command run (from the repo root):

```
for c in check_old_refs check_claims check_numbers; do
  python3 checks/$c.py tests/fixtures/good_report.md; echo "$c good_report.md: exit $?"
  python3 checks/$c.py tests/fixtures/bad_report.md; echo "$c bad_report.md: exit $?"
done
python3 checks/check_numbers.py --company; echo "check_numbers --company: exit $?"
```

Output (first pass):

```
check_old_refs good_report.md: exit 0
check_old_refs bad_report.md: exit 1
check_claims good_report.md: exit 0
check_claims bad_report.md: exit 1
check_numbers good_report.md: exit 0
check_numbers bad_report.md: exit 1
check_numbers --company: exit 1
FAIL — the numbers have a problem:
  - stock.csv line 389: available is written as 48 but should be 18 — the cell does not follow the rule
  - finance/month_close.csv line 3: revenue_us_usd is written as 26047320 but should be 25841020 — the cell does not follow the rule
```

Second pass on the good report: `exit 0` again, identical results — the same input gives the same exit every time.

The acceptance-owner count for `factory/skills/offer-page/acceptance.md` (script output):

```
items: 10 auto: 6 reviewer: 4
```

**The classification sentence:** the 6 `[auto]` items are the deterministic space — a script recomputes them from `company/` and returns the same `exit 0`/`exit 1` on every run (that is what just happened with the fixtures and with the planted `--company` trap) — while the 4 `[reviewer]` items (tone, sources read as text, the publishing place) are the latent space: they need judgment, so no script decides them.
