# t11 — the brand is a checkable spec (idea 15)

**The rules of `company/tone.md`, this repo's decomposed brand:**

1. Simple, direct English — short sentences that read well on mobile.
2. Numbers come from `company/` files — never a number from your head, and never a
   dressed-up number.
3. No exaggeration and no promises beyond the policies (returns, warranty, shipping
   dates).
4. To the customer: respect and clarity — no dodging, no rambling.
5. Internal (reports/decisions): the truth as it is, a mistake is called a mistake, and
   who fixes it is decided.

For reference, the same idea enforced for real in this repo: `checks/check_claims.py`
refuses any claim without a `Source: company/...` line.

**Scorer output on `data/ad_draft.md` (before the fix):**

```
- rule 1 (short sentences): 2 sentence(s) over 25 words, longest 52 words
- rule 2 (numbers from company files): number(s) 12,000, 2,990 with no Source: company/ line
- rule 3 (no exaggeration): exaggeration: best deal/price claim
- rule 3 (no exaggeration): promise word: guaranteed
- rule 3 (no exaggeration): pressure line: fear of missing out
violations: 5
```

**The fixed draft (after the fix):**

```
## Atlas Home - autumn appliance event

The Atlas Digital Air Fryer 5 L is 2,990 USD.
Source: company/prices_us.csv (valid from 2026-11-01)

Returns: kitchen-small products can go back unused within 14 days of delivery.
Source: company/policy_rules.csv
```

**Scorer output on the fixed draft:**

```
violations: 0
```

**What the decomposition bought, and who judges the rest:** decomposing the brand into
rules turned the impossible instruction "make it great" into codified, verifiable rules
a script can count — and the human still judges the part no rule reaches (voice, taste,
whether this campaign is any good), exactly the repo's split between `checks/` and the
gate.
