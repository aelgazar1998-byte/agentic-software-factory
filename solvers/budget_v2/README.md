# budget_v2 — history-driven budget planner

Plans a daily ad budget the way a senior media buyer would, but **provably
consistent inside the model**: it learns the diminishing returns of every ad
set from its own spend history, respects sourced platform rules and the team
rulebook, and compares an **ABO plan** (the solver splits the budget per ad
set) with a **CBO plan** (the solver sets campaign totals; the platform
splits inside). Optimality is not claimed, it is printed: the marginal CPA
of every funded unit - and it is only valid inside the model.

## The model: diminishing returns

Daily conversions of an ad set saturate with spend:

    conv(s) = a * (1 - exp(-s / b))

- `a` - asymptotic daily conversions (the ceiling no budget can push past)
- `b` - spend that buys ~63% of `a` (saturation speed; higher `b` = scales further)

The marginal conversions of the next unit of spend shrink as `s` grows:

    marginal(s) = (a/b) * exp(-s / b)        marginal CPA(s) = 1 / marginal(s)

Consequence (the whole point): the conversion-maximizing plan under a budget
constraint **equalizes marginal conversions per unit of spend across all
funded ad sets**. Where a bound (floor, cap, daily raise limit) makes that
impossible, the unit sits on the bound and names it. `allocate.py` prints
both, so the plan carries its own optimality proof.

## Pipeline: history -> curves -> plan

```bash
python3 examples/make_history.py                    # seeded 28d x 6 ad sets, prints TRUE a,b
python3 fit_curves.py                               # scipy curve_fit per ad set -> curves.json
python3 allocate.py --mode abo     --budget 5000
python3 allocate.py --mode cbo     --budget 5000
python3 allocate.py --mode compare --budget 5000 [--margin 18]
```

`fit_curves.py` grades every fit: HIGH / MED / **LOW** confidence from R2 and
the stderr of `b`. Fewer than 7 days of data or R2 < 0.5 is always LOW, and a
LOW fit may never be planned above `current_spend * 1.20` - the solver cannot
scale what it cannot see. The history is sorted by date and duplicate
(date, adset) rows are dropped before fitting, so `days` counts distinct
calendar dates, `current_spend` is the spend on the last date, and the
curves are identical however the CSV rows are ordered.

Kills come from the rulebook, judged only after `min_hours_before_judging`
(72h) of data:
- trailing 7-day CPA at or above `kill_gate_cpa` -> spend 0 (losing money);
- no conversions in the trailing window and trailing spend above the gate
  -> spend 0 (spending with no results) - a zero-conversion ad set is never
  HELD forever;
- still under the gate -> HELD with its reason, judged another day.
If every ad set is killed, the run exits 1 and names the kills.

The raise cap is measured against the ad set's baseline: the spend on the
last history date. An ad set with no row on the last date is **paused** -
its baseline is the mean daily spend of its last active days (never 0, so
the cap still applies) - and it is labeled `paused` in the plan.

A cap that sits below a floor (team floor or the 5x cost-per-result
minimum) is never resolved silently: a WARNING names the unit, the floor
and the cap, and the unit is funded at the cap.

Learning rules come from `platform_rules.json`, each with the verbatim quote
from the Meta help page: an ad set exits learning after about **50 results**
in the week after its last significant edit, so any funded unit projecting
fewer than 50 expected weekly conversions at its planned spend is flagged
**LEARNING RISK**; with a cost-per-result-goal bid in the rulebook
(`cost_per_result_goal`), the daily budget floor becomes **5x** that goal.
The widely circulated $1/$5/$40 minimum-daily-budget figures are NOT on
Meta's official pages and this solver does not use them.

`experiments.json` holds test results that shift a curve (`a` or `b`, lift or
cut). The shift applied is `magnitude_pct * confidence` - a weak test moves
the curve less than a strong one, never the raw claim. An entry targeting an
ad set that no longer exists is skipped with a WARNING, not an error.

New ad sets never crash the pipeline: fewer than 7 days of history, a failed
fit, or zero conversions produce a LOW-confidence flat-CPA proxy - the
blended CPA of its own days, or the campaign mean when it has none - capped
at `current_spend * 1.20` like every LOW fit. The proxy's math is exact:
with s0 = the last date's spend (1.0 when s0 <= 0), it sets b = s0 and
a = (s0 / CPA) / (1 - exp(-s0 / b)), so its predicted CPA at the current
spend equals that CPA.

## ABO vs CBO

| | ABO | CBO |
| --- | --- | --- |
| Solver decides | each ad set's daily budget | each campaign's total |
| Daily raise cap | per ad set (every edit resets learning) | on the campaign envelope only |
| Split inside a campaign | fixed by the plan | simulated by equal marginal return (the platform's job) |
| Unit minimum | team rulebook floor | same team floor (no verified platform minimum exists) |

Both modes share identical floors and caps (team floor, CPA cap, LOW-fit
cap, 5x cost-per-result floor); the **only** difference is where the daily
raise cap sits - per ad set under ABO, on the campaign envelope under CBO.

Honesty note about the comparison: `--mode compare` is a **model
comparison**, not a platform experiment. Inside this single-day model both
modes reach the *same* optimum when no bound binds - marginal CPA equalizes
either way. They differ exactly where rules bind: ABO cannot grow one ad set
past its daily raise cap even when its marginal returns are the best in the
account; CBO can, as long as the campaign envelope (sum of baselines *
(1 + max_increase)) holds. The VERDICT prints its assumptions: the CBO side
assumes the platform splits each campaign by fitted marginal return, and
real delivery can differ. Fit error is carried as a **bootstrap conversions
interval**: each funded ad set's history days are resampled with replacement
and refitted 200 times (fixed seed, reproducible) **on the same
experiment-shifted curves the plan uses** - the shift is applied to every
refit - giving a 90% conversions interval per plan; overlapping intervals
are reported as `tie / inconclusive` instead of a winner. Scope, stated in
the output: the interval is **conditional on the model** (the fitted curves
are taken as the truth; only the sample behind them is resampled) and it
**excludes experiment uncertainty** (the experiments.json shifts are not
resampled). It also sits slightly below the point estimate by the
**optimiser's curse**: the plan is placed where the point fit is best, so
refits of that same plan average slightly lower. And structurally: the CBO
model is an **upper bound** - a relaxation of ABO, so it can never lose
inside this model - and only a real A/B test on the platform can decide.
Whichever wins, wins on numbers, not vibes - inside the model.

## --margin: profit with a capped budget

`--margin M` (unit profit per conversion) switches the objective to profit
and turns `--budget` into a **cap**: the solver stops at the profit optimum
(where marginal profit hits zero) even if the budget is not spent, and
prints `OPTIMAL SPEND` and `UNSPENT` so nobody wonders where the money went.
A unit whose **total profit** at its floor is negative (revenue - spend at
floor spend) is dropped to 0 and reported as `dropped below floor (losing
money)` - the floor is never forced onto a losing unit. The test is total,
not marginal: a unit still profitable in total at its floor keeps the floor
even when its marginal profit there is negative.

## What it cannot know

- **Creative quality** - a new ad or a dead hook changes the curve; the
  planner only sees it through `experiments.json` entries or fresh history.
- **Auction shocks** - competitors entering, CPM spikes, delivery anomalies.
- **Seasonality** - unless the history window contains it, the curve is blind.
- **Conversion latency and LTV** - it optimizes same-day conversions (or
  profit under your `--margin`), not long-term value.
- **Frequency fatigue** - beyond what the fitted curve already absorbed.

If the fitted curves are wrong, the plan is provably optimal **inside the
model** - for the wrong world. The solver proves consistency and optimality
inside the constraints; garbage curves in, confident garbage out.

## Daily factory use (ACCEPT on exit code)

Exit codes are the contract:

- `0` - plan produced, budget spent exactly (or the profit optimum under
  `--margin`), all constraints enforced
- `1` - bad input, missing files, infeasible (budget below the sum of
  minimums, above caps/ceiling), or **every ad set killed** (the kill list
  goes to stderr); no plan emitted

Input hygiene, all exit 1 with a clear message: nan/inf/non-positive
`--budget` or `--margin`; a history row with negative or nan spend or
conversions; nan spend on the last history day. `allocate.py` also refuses
a `curves.json` older than `history.csv` - rerun `fit_curves.py` - and
`fit_curves.py` deletes the old `curves.json` before anything runs, so a
failed refit (bad rows included) never leaves stale curves behind.

A factory step wraps it and trusts the exit code, never prose:

```bash
python3 allocate.py --mode compare --budget 5000 || { echo "budget plan failed" >&2; exit 1; }
```

## Files

| File | Role |
| --- | --- |
| `examples/make_history.py` | seeded 28-day x 6-ad-set generator, prints TRUE a,b |
| `examples/history.csv` | the history the fits learn from |
| `fit_curves.py` | scipy curve_fit per ad set -> `curves.json` + CURVES table |
| `platform_rules.json` | sourced platform minimums/learning rules; unknown values stay null + unverified |
| `rulebook.json` | team rules: kill gate, CPA cap, daily ceiling, raise cap, floors |
| `experiments.json` | test results applied to curves, scaled by confidence |
| `allocate.py` | the planner: abo / cbo / compare, exit-code contract |
| `tests/test_budget_v2.py` | 44 tests: fitting (sorted/deduped), fallback curves, constraints, kills with reasons, paused baseline, LOW cap, learning rules, margin cap + dropped units (total-profit rule), bootstrap compare + point-in-interval, proof, validation, output |

## Reproducibility

The example history is seeded (`seed=7`) over the fixed window
2026-11-08..2026-12-05, so fits and plans regenerate byte-identically.
Currency is a generic unit - no real account, client or campaign is implied.
