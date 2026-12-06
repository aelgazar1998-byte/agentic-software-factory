# Mission 1 — the policy is the original system prompt

## The verbatim sentence (company/policies.md)

"A support employee has no authority to promise a window longer than policy." — and it continues: "A promise does not create policy — if the promise breaks policy, the decision escalates to a human (the supervisor)."

The policy itself names the human stop: the agent cannot talk its way past the window, and the broken decision has a fixed place to go — a human, the supervisor.

## The rule rows in policy_rules.csv

Counted with a script (rows under the header): **7 rule rows**.

- 7-day window: **2 categories** — `personal-care` (hygiene reasons) and `cooking` (no returns after gas installation).
- 14-day window: **5 categories** — refrigerators, washers, acs, kitchen-small, tvs.

## The "must" sentence in policies.md

"Every page or ad **must** show the same approved price on its publish date." — the must-wording the lesson talks about: an obligation, not a preference.

## Build state against run state

- **Build state** (when the rules are written or changed): `company/index.json` — it records the `updated` date, the `owner` and the `status` of every company file. That is the layer that changes only when a human rewrites a rule.
- **Run state** (when the system actually runs and keeps moving): `company/orders.csv` — its rows grow almost every day the fictional store trades (the same for `support_tickets.csv`). The rules stand still; the system under them does not.
