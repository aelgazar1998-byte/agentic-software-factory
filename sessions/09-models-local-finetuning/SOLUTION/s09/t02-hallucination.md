# t02 — hallucination is inevitable, the tool is the fix (idea 5)

I wrote a report the way a confident model would: the number came from my head, and the
sentence carried a claim marker. Saved as s09/t02-invented-report.md:

```
# invented delivery report (a hallucination on purpose)

The November expenses were 2000000 USD, and this is the cheapest month we ever had.
check: expenses.csv 2026-11 total_usd=2000000
```

Then I ran the repo's tools on it (from the repo root):

```
$ python3 checks/check_numbers.py sessions/09-models-local-finetuning/SOLUTION/s09/t02-invented-report.md
FAIL — the numbers have a problem:
  - check: expenses.csv 2026-11 total_usd=2000000 — recompute gave 1806200. The number is not derived from the file.
exit=1
```

```
$ python3 checks/check_claims.py sessions/09-models-local-finetuning/SOLUTION/s09/t02-invented-report.md
FAIL — claims without a source:
  - t02-invented-report.md line 3: claim without a source — "The November expenses were 2000000 USD, and this is the cheapest month we ever h"
exit=1
```

## Why the model had to invent it, and why the tool fixes it

- The context window is the working memory: only what is in it right now, word for word.
  My invented report had the number in the context, but the real file (company/expenses.csv)
  was not — and the parameters are only a vague recollection: they remember the shape of an
  expenses answer, not this month's value.
- Hallucination is not a bug in the code — it is the training objective working as designed:
  produce the most plausible continuation, confidently, even when the fact is missing.
  2000000 looks exactly like an expenses total; 1806200 is what the file says.
- The fix is not a promise to be honest, it is a tool: check_numbers recomputes the claim
  from company/ and refuses ("not derived from the file"), and check_claims refuses a claim
  without a Source line. In model terms: the tool fetches the fact into the context window,
  where the model can read it instead of recalling it.
