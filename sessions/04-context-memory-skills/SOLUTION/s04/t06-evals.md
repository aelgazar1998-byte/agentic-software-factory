# Mission 6 — pass-fail evals you can count

Command run (from the repo root):

```
python3 - <<'EOF'
import re,glob
for s in sorted(glob.glob('factory/skills/*/acceptance.md')):
    line=s.split('/')[2]
    a=open(s).read()
    n=len(re.findall(r'^\d+\. ',a,re.M))
    print('%s: %d items'%(line,n))
EOF
```

Output:

```
_template: 10 items
offer-page: 10 items
partner-first-message: 12 items
return-decision: 13 items
weekly-report: 11 items
```

The production lines: offer-page: 10 items · weekly-report: 11 items · partner-first-message: 12 items · return-decision: 13 items. (The template itself carries 10 — the hiring form ships with the full eval skeleton.)

## My pass-fail checks

For the line I hired in Mission 2 (`month-close`) — each check is one verdict, no scores:

- PASS if every number in the memo has a `check:` line that recomputes from `company/finance/month_close.csv` to the same value.
- PASS if the status line quotes the CSV status verbatim (a provisional month is never written "closed").
- PASS if the expenses total in the memo equals the sum of the matching lines in `company/expenses.csv`.
- PASS if no cited file is missing from `company/index.json` (an unindexed file = FAIL).
