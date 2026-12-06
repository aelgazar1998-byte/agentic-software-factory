# Exercises

Five missions. Each one ships ready-made input files under `missions/` -
predict the result on paper first, run the block from
`business-factory/solvers` (use the repo's `.venv/bin/python`; `bash
run_all.sh` creates it), then compare with the printed proof. The `expect`
blocks are literal lines from real runs, including the exit code (`RC=`) -
never edit anything under `examples/`.

## Mission 1 - Read the rule-set proof

`missions/m1_rules.json` holds four rules over roas/spend/hours/frequency
(`hours_live` is typed `int` in the `types` map). Before running, predict:
which pairs of rules with **different actions** (kill / hold / scale) can
fire together on one valid state, and which valid states fire nothing?
Then run:

```run
python rules_z3.py missions/m1_rules.json
```

```expect
CONTRADICTION: R1_kill_after_learning(kill) vs R4_scale_big_spend_push(scale)
  counterexample state: roas=0.0, spend=301.0, hours_live=13, frequency=0.0
CONTRADICTION: R3_hold_learning_window(hold) vs R4_scale_big_spend_push(scale)
  counterexample state: roas=1.0, spend=301.0, hours_live=0, frequency=0.0
GAP: no rule covers state roas=0.0, spend=0.0, hours_live=0, frequency=0.0
RC=0
```

Two contradictions: the kill rule and the scale rule share the state
`roas<1, hours>12, spend>300`, and the hold rule and the scale rule share
`roas in [1,2], hours<=12, spend>300` - any two different actions firing
together count, not just kill vs scale. One state fires nothing at all:
the gap. Fix either by tightening a `when` or adding a rule for the hole.

## Mission 2 - Tighten the CPA cap to 15

`missions/m2_budget.json` is the example campaign set with `cpa_cap` 15.
Careful with the honest prediction: with the cap at 15, `retargeting_7d`
(CPA 12) and `retention_repeat_buyers` (CPA 9) stay eligible - but
`cold_broad` (CPA 18) is over the cap too, alongside `lookalike_1pct`
(22) and `advantage_plus_broad` (40). Two campaigns whose maxima sum to
420.00 cannot absorb the 1000.00 budget, so the split is impossible:

```run
python budget_ortools.py missions/m2_budget.json
python budget_ortools.py missions/m2_tight_budget.json
```

```expect
INFEASIBLE: eligible campaigns cap out at 420.00, below the 1000.00 budget; over the cap: cold_broad (18.00), lookalike_1pct (22.00), advantage_plus_broad (40.00)
RC=1
ALLOCATION (daily budget 300.00, CPA cap 15.00)
retargeting_7d                  100.00    300.00      180.00        15.00
retention_repeat_buyers          30.00    120.00      120.00        13.33
cold_broad                           -         -        0.00 skipped: CPA above cap
TOTAL                                -         -      300.00        28.33
RC=0
```

The first run prints `INFEASIBLE` with the reason and exits 1. The second
run lowers the budget to 300.00 so the eligible pair can absorb it: watch
the money pile onto the cheaper-conversion campaign first (retention at
CPA 9 beats retargeting at CPA 12) until it hits its max, and the three
over-cap campaigns print `skipped: CPA above cap`.

## Mission 3 - Close the placement gap

In `missions/m3_placements.json`, `marketplace_feed` allows at most 20%
text but `promo_slideshow` carries 30%, so nothing can run there. The
first command proves it as SAT: the cover assumption for the placement
cannot be satisfied, and the UNSAT core names it. The second command runs
the fixed copy `missions/m3_fixed_placements.json` (`max_text_share`
relaxed to 0.35). Predict which matrix cell flips to `Y`:

```run
python placement_pysat.py missions/m3_placements.json
python placement_pysat.py missions/m3_fixed_placements.json
```

```expect
promo_slideshow      .            .          .      .        .
UNSAT core: cover(marketplace_feed) - no creative covers marketplace_feed (SAT proof of gap)
PLACEMENT GAP: marketplace_feed has no valid creative
RC=0
promo_slideshow      .            .          .      .        Y
UNSAT core: none - every placement cover assumption is satisfiable
PLACEMENT GAP: none - every placement has at least one valid creative
RC=0
```

Only `promo_slideshow` x `marketplace_feed` changes - and the gap line
disappears. If your predicted cell was wrong, the matrix shows exactly
which requirement still fails.

## Mission 4 - Overload the calendar

`missions/m4_schedule.json` squeezes 7 tests into 7 days with
`slots_per_day` 1 and `max_tests_per_day` 1 - exactly one test per day,
and the two `cold_broad` hooks must land on different days. Predict the
full grid before running. Then `missions/m4_overloaded.json` adds an
8th test while keeping capacity at 1 test/day: 14 slots exist, but 8
tests cannot fit 7 days at one test per day - predict `INFEASIBLE` first:

```run
python schedule_cpsat.py missions/m4_schedule.json
python schedule_cpsat.py missions/m4_overloaded.json
```

```expect
SCHEDULE (max 1 tests/day, same audience never shares a slot)
mon                  | hook_problem_callout
tue                  | founder_story
wed                  | offer_banner
thu                  | hook_stat
fri                  | hook_question
sat                  | ugc_unboxing
sun                  | bts_studio
RC=0
INFEASIBLE: no valid schedule exists for these constraints
RC=1
```

(Honest note: the earlier draft of this exercise claimed 7 tests with one
slot per day were infeasible - wrong, they schedule fine, as you can see.
It takes 8 tests against 7 days to make it truly infeasible.)

## Mission 5 - Fix the logo, break the collar

`missions/m5_candidate_layers.json` grows the logo to `[880, 100, 130,
80]` - the width passes 120, but `min_logo_px` needs **both** dimensions
and the 80px height is still under 120, so it FAILS (this exercise
formerly claimed it would pass; it does not). The collar is shrunk to
width 120, so `collar_w/body_w = 120/560 = 0.2143` falls below the
allowed `[0.22, 0.38]` and FAILS too. Run the layout proof, measure the
reference at these boxes, then diff candidate vs reference - note the
per-layer delta-E samples each layer from its OWN box (the spec's box in
the reference, the candidate's box in the candidate) and the full-canvas
background is labeled `whole image`:

```run
python visual/layout_z3.py missions/m5_ref_spec.json missions/m5_candidate_layers.json
python visual/measure.py examples/reference.png --layers missions/m5_candidate_layers.json
python visual/compare_ref.py examples/reference.png examples/candidate.png --layers missions/m5_candidate_layers.json --spec missions/m5_ref_spec.json
```

```expect
LAYOUT collar_ratio: FAIL (collar_w/body_w = 0.2143 outside [0.2200, 0.3800])
LAYOUT min_logo_px: FAIL (logo box 130x80px < 120px minimum)
LAYOUT VERDICT: FAIL
RC=0
  "file": "examples/reference.png",
  "mean_luminance": 190.65,
      "mean_hex": "#c92433",
RC=0
  "dominant_delta_e_mean": 8.47,
      "scope": "whole image",
      "size_diff_pct": 33.33,
  "layer_box_source": "reference: spec reference_layers; candidate: layers file",
  "layer_color_delta_e_mean": 10.41
RC=0
```

The REF_DIFF numbers prove the two failing rules visually too: the collar
box changed size by 33.33% (over the 12% geometry tolerance) and the
per-layer delta-E mean stays well above 0 because the candidate still
carries the warm color shift.
