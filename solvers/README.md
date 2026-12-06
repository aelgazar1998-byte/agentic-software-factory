# Solvers toolbox

A **solver** takes a problem written as explicit constraints (numbers, ranges,
rules) and returns a result that is *proven* to satisfy them - or a proof that
no result exists, plus a counterexample. This toolbox turns fuzzy ad-review
judgments ("the logo looks too small", "we are overspending on cold traffic")
into deterministic checks a machine can settle: rule sets are proven
consistent or full of holes, budgets are split optimally, placements and
schedules are validated, and ad images are measured and compared in numbers.

## Pick a solver

| Problem | Tool | Why it is strong | Example |
| --- | --- | --- | --- |
| Two ad rules that conflict, or a state no rule covers | Z3 (SMT) | Proves satisfiability over metric domains and prints counterexample states | `rules_z3.py` + `examples/rules.json` |
| Split a daily budget across campaigns optimally | OR-Tools LP (GLOP) | Exact optimum of a linear objective under min/max/cap constraints | `budget_ortools.py` + `examples/budget.json` |
| Split a budget across ad sets with learned diminishing returns | budget_v2 (scipy curve_fit + water-filling) | Fits a saturating curve per ad set from history, enforces sourced platform rules + team rulebook (kills, CPA cap, LOW-fit caps, raise limits), proves optimality by equal marginal CPA, and compares ABO vs CBO with a numeric VERDICT | `budget_v2/allocate.py` + `budget_v2/examples/history.csv` |
| Which creatives can run on which placements, and where nothing fits | PySAT (SAT) | Boolean CNF: one variable per (creative, placement), every measured requirement pinned as a unit clause plus an implication, a per-placement "covered" assumption tied to an at-least-one clause; the UNSAT core names one blocked placement at a time and the matrix lists the rest. Note: the requirement checks themselves (aspect, duration, captions, safe zone) are computed in Python and pinned as facts; SAT only proves coverage given those facts | `placement_pysat.py` + `examples/placements.json` |
| Timetable creative tests into slots with capacity and collision rules | CP-SAT | Constraint propagation beats brute force on scheduling combos | `schedule_cpsat.py` + `examples/schedule.json` |
| Same budget model in a portable declarative file | MiniZinc (optional) | One `.mzn` model, any backend solver; language for teaching models | `minizinc/budget.mzn` |
| Measure an image: colors, luminance, layer boxes | Pillow + NumPy + scikit-image | Pixels to numbers: k-means dominants, CIELab, per-layer stats | `visual/measure.py` |
| Check a layout against reference rules | Z3 over measured values | Safe zone, text size, z-order, overlaps, ratios - each rule a proof | `visual/layout_z3.py` |
| Diff a candidate ad against the reference | CIEDE2000 (scikit-image) | Perceptual color distance, luminance and geometry diffs vs tolerance | `visual/compare_ref.py` |

Run everything: `bash run_all.sh` (creates `.venv` via `install.sh` on first
run, then executes every example; example images are only redrawn when
missing, or force a redraw with `bash run_all.sh --regen`). Tests:
`.venv/bin/python -m pytest -q tests`.

**Python range:** built and tested on CPython 3.14 (macOS arm64). Older
versions down to 3.10 generally work but are not CI-verified here - after
any Python upgrade, re-check the pins with `pip index versions <pkg>` and
re-run `install.sh`. (`python-sat` has no stable non-prerelease release
upstream, so `requirements.txt` pins a floor for it and lets pip resolve
the newest build.)

## Visual pipeline

1. `examples/make_examples.py` draws `reference.png` and `candidate.png`
   (candidate = known warm color shift + smaller logo) and writes
   `ref_spec.json` + `candidate_layers.json`.
2. `visual/measure.py IMAGE [--layers layers.json]` prints `MEASURE` JSON:
   size, aspect, mean luminance, contrast, dominant colors (hex + Lab +
   share), and per-layer box stats.
3. `visual/layout_z3.py SPEC CANDIDATE` prints a `LAYOUT` pass/fail line per
   rule with the violating values, and a final `LAYOUT VERDICT`.
4. `visual/compare_ref.py REF CAND [--layers ...] [--spec ...]` prints
   `REF_DIFF` JSON: CIEDE2000 deltas for dominant and per-layer colors,
   luminance diff, and size/ratio diffs vs the spec tolerance.

Garment-part boxes (collar, sleeve, body) come from an annotator or a vision
model; the solver never invents them - it only checks the boxes it is given.

## What a solver cannot judge

A solver proves consistency and optimality *inside the constraints you wrote*.
It cannot judge:

- **Taste** - whether the design is actually good or on-brand.
- **Hook quality** - whether the first second of an ad stops the scroll.
- **Predicted CTR / conversion lift** - that needs an evaluation model or a
  human test, not a constraint check.

If the constraints are wrong, the solver proves the wrong thing with perfect
confidence.

## How a factory agent uses it

1. The LLM writes the problem as JSON constraints (rules, budget, placements,
   schedule, layers) - never free text.
2. The solver returns a proof: a satisfying assignment, an optimum, or a
   counterexample/gap.
3. The pipeline's ACCEPT step reads the exit code: 0 = proof produced,
   1 = bad input or infeasible. No prose is trusted.
