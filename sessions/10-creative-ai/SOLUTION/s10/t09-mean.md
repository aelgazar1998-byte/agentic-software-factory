# t09 — slop is the mean (idea 14)

Script run on `data/blurbs.txt` (PRACTICE DATA):

```
blurbs 10
start Introducing 7
seamless rows 10
everyday rows 10
rows with a digit 0
```

(seamless and everyday counted case-insensitively; "Everyday meals, elevated..." is the
capital-E case the naive count misses.)

**What the counts prove about regression to the mean:** 7 of 10 open with the same
word, "Introducing"; "seamless" appears in 10 of 10 and "everyday" in 10 of 10; and no digit appears in any of the ten lines — the model keeps landing on the most likely
sentence, which is the average of its training distribution, and greatness lives in the
tails of that distribution, not in its average. That is the mechanical cause of slop.

**The rewrite — break the pattern on purpose, with a fact instead of an adjective:**

> The Atlas Digital Air Fryer 5 L is 2,990 USD, and kitchen-small products come back
> unused within 14 days of delivery.
> Source: company/prices_us.csv (valid from 2026-11-01)
> Source: company/policy_rules.csv (kitchen-small, 14 days, unused)

Real name, real price, real returns window — all from company files, none invented.
