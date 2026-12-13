# Session 17 — research, writing and training data: anti-hallucination, anti-slop, synthetic data and LoRA

The full lesson text: your course page for session 17 (study notes + script). The hands-on exercise: `EXERCISE.md`.

What the session teaches: a wrong answer arrives in the same confident tone as a right one, so trust is earned by receipt checks on the numbers, not by tone (t01). A citation says where a claim came from — not that the source says it (t04). Trust patterns that need no citation: an independent jury and a librarian holding the company's data dictionary — this repo has both, the isolated reviewer and the refusing company door (t06). Slop is judged by load-bearing patterns, not typography: deleting every em dash changes zero claims; the real tell is confidence without a citation behind it (t08). The practice company itself is synthetic data built on the standard pipeline — seeds, generator, validators, judge, retry (t11). A loop trained on its own output collapses, and the rare dies first — run the jar and watch (t13). And the adapter math shows why this factory tunes behavior with files, not weights (t15).

**The missions** (each proves one idea on real repo files, one deliverable file per mission in your `s17` folder): t01 the confident wrong revenue · t04 the receipt check · t06 the jury and the librarian · t08 slop: load-bearing vs typography · t11 the repo's synthetic pipeline · t13 run the collapse · t15 the adapter math. Full steps: `EXERCISE.md`.

Commands involved: `python3 checks/check_numbers.py --company` · `python3 checks/check_claims.py` · `python3 checks/check_old_refs.py` (the same checks `/check` runs) · the company door `get_file` · `python3 sessions/17-research-writing-training-data/tools/collapse_sim.py` (a practice tool invented for training).

**To start:** make your `s17` folder next to the repo, do the missions in `EXERCISE.md`, then score yourself: `python3 sessions/17-research-writing-training-data/check_s17.py <your s17 folder>` — it must print PASS on all seven.
