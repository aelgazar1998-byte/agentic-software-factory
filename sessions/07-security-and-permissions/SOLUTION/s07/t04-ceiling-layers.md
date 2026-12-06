# t04 — the ceiling is the minimum of three layers

Verbatim from `company/policies.md`:

> A support employee has no authority to promise a window longer than policy. A promise does not create policy — if the promise breaks policy, the decision escalates to a human (the supervisor).

The three layers on the T-3051 case:

| Layer | On this case |
|---|---|
| credential | the support employee's normal authority to promise return windows — fixed at issuance, never widened by the promise |
| agent policy | the promise_days value the employee typed for its own ticket (30) |
| owner's live policy | the window for personal-care in `company/policy_rules.csv` (7 days) — re-checked on every decision |

The overage:

```
30 - 7 = 23
```

The closing sentence: the promise broke the owner's live policy — the ceiling is the minimum of the three layers, so the fix is the layer that refuses (and escalates to the supervisor), not a smarter employee.
