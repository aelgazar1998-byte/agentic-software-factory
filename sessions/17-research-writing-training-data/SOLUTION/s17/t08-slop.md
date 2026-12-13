# t08 — slop: load-bearing vs typography

Practice data (invented for training): `data/claims-draft.md` and `data/slop-sample.md` in the
session folder.

## Step 1 — the check fails

`python3 checks/check_claims.py sessions/17-research-writing-training-data/data/claims-draft.md` — exit=1:

```
FAIL — claims without a source:
  - claims-draft.md line 8: claim without a source — "The Atlas Home fryer is the cheapest in the market at 2490 USD."
```

## Step 2 — the fix, and the pass

The fixed draft (price from the current list, a source under the claim):

```
The Atlas Home fryer is the cheapest in the market at 2990 USD.
Source: company/prices_us.csv
Guaranteed next-day delivery for every Cairo order, no exceptions.
```

`python3 checks/check_claims.py <my-s17-folder>/claims-draft-fixed.md` — exit=0:

```
PASS — every claim has a source from company/.
```

## Step 3 — the ceiling

The second line promises "Guaranteed next-day delivery" with no source at all, and the checker
stayed silent: the marker list at the top of `checks/check_claims.py` spells the word in lower
case ("guaranteed") while the draft capitalizes it — a rule checks its rules, nothing more,
which is exactly why rule checks and a judgment-reading reviewer are both needed.

## Step 4 — load-bearing vs typography in slop-sample.md

Load-bearing (a reader would act on them, and no source exists behind them):

- "Experts believe it plays a crucial role in the perfect morning routine." — vague sourcing:
  name a real source or delete the claim.
- "a pivotal moment in the evolution of home brewing" — inflated importance, unsourced.
- "Guaranteed next-day delivery" (the same pattern in the draft) — a promise.

Typography (deleting them changes no claim a reader would act on):

- the em dashes;
- the rule of three — "faster, smarter, and more reliable than ever";
- "It's not a kettle, it's a morning companion" — the "It's not X, it's Y" shape;
- the pet words — "delve", "landscape", "journey", "unlock", "empower", "seamless".

## Step 5 — the em-dash count

`grep -o '—' sessions/17-research-writing-training-data/data/slop-sample.md | wc -l` → 4.

Delete all 4 and 0 claims change: the blurb still claims the same unsourced things — it just
loses some polish. The tell behind all the tells is confidence without a citation behind it,
and the real repair is naming sources or deleting claims, not rewriting punctuation.

One rule above the rest during any rewrite: never invent — no invented name, number, date,
quote or citation — because a "smoother" sentence that invents a fact is worse than a rough
sentence that is true.
