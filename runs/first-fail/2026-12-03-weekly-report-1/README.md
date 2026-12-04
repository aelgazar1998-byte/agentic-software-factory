# First real failure — weekly-report (2026-12-03)

- a full real run: the four checks passed on v1.md, and we stopped in round 2 before the analyst delivered (calc_numbers-r2.py was rotated away and never written).
- the independent reviewer said FAIL although the content was clean — the failure was in the paperwork, not in the work.
- the reviewer's words from review-v1.md: "the failure came from an **evidence gap** in items 1, 2 and 10 — the report carries no reference to the checks' run result or a PASS log, and the QC rule is: a delivery without verification evidence = rejected".
- the cause: items 1, 2 and 10 mixed auto and reviewer work in one item — the reviewer judges from the output alone, so it demanded evidence it could not see (the log and the scripts live outside its folder).
- the fix: every item in acceptance.md has exactly one owner — an [auto] item's script writes its evidence into auto-vN.txt, and a [reviewer] item is judged by the independent reviewer from the output alone.
- and the reviewer is sent a prompt telling it to judge only the [reviewer] items, while the runner enforces the [auto] items itself and closes the run if they fail.
- this folder is the record of the logged failure — the runner, the checks and the count do not include it in new runs.
