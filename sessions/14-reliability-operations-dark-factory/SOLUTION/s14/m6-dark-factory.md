# Mission 6 — the dark factory: validation instead of review

Commands run, from the repo root:

```
python3 sessions/14-reliability-operations-dark-factory/tools/validate_all.py
python3 checks/check_run.py runs/2026-12-03-weekly-report-1
grep -n "2490 USD" runs/2026-12-03-offer-page-planted-1/v1.md
grep -n "not ok" runs/2026-12-03-offer-page-planted-1/review-v1.md
tail -1 runs/2026-12-03-weekly-report-1/gate.md
```

Pasted output (validate_all.py — the per-part list, then the summary):

```
FAIL - first-fail

the mold (check_run.py) over 26 recorded parts: PASS 18 | FAIL 8 | pass rate 69.2%
error bars (Wilson 95% interval): 50.0% - 83.5% - a rate with a range, not one boolean
the error signal e(t) = 30.8% of parts fail the mold as they stand - this number is what a closed loop would drive down
```

(The full per-part sweep: the 4 planted folders FAIL, the 4 archive/incomplete folders FAIL, and the 18 real runs — offer-page 1-3, offer-page-after 1-3, offer-page-one-chat 1-3, partner-first-message 1-3, return-decision 1-3, weekly-report 1-3 — all PASS.)

Pasted output (the check that /check wraps):

```
PASS — 2026-12-03-weekly-report-1: complete run, final version passed every check.
```

Pasted output (the builder's claim, and the judge's verdict on the same number):

```
6:**2490 USD** — the approved price for the US market, valid from 2026-11-01.
9:| 5 | Every number on the page carries a "Source: company/<file>" line and a "check:" line with the same number | reviewer | not ok | The price in the text is "2490 USD" while its check line says "price_usd=2990" — the two numbers are not the same number (the other numbers 28/12/16/14 each have a check matching the text number). |
```

Pasted output (the gate):

```
**Waiting for human approval — nothing leaves without it.**
```

The three one-line answers:

- The builder's claim has weight zero because this factory scores nothing by what the worker asserts — the check recomputed the price against the source (2990, current price list) and the review item reads not ok; a claim that disagrees with its own check line is a rejection, the same injection-molding logic as the dark factory: the test suite is the mold, not the worker's word.
- The closed loop is what turns the error signal down: e(t) was the v1 rejections of offer-page-1 to -3, the brief was fixed, and the fixed versions (runs/2026-12-03-offer-page-after-1, -2 and -3) all PASS the same mold today — nobody rewrote the outputs by hand; the input (the brief) moved and the parts came out right.
- What reaches the human is the undecidable: the 18-vs-8 judgment is by rule, but "this weekly report is good to send" is not decidable by a script — so the gate holds it, and its last line is the factory's exit rule: "**Waiting for human approval — nothing leaves without it.**"
