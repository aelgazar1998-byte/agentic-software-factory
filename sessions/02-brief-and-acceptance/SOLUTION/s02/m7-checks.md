# Mission 7 — the executor does not grade itself

**The 4 × 2 table** (exit codes from the real runs):

| check | good_report.md | bad_report.md |
|---|---|---|
| check_old_refs | exit 0 — PASS | exit 1 — FAIL (cites a price file with status old) |
| check_claims | exit 0 — PASS | exit 1 — FAIL (a claim with no source line) |
| check_numbers | exit 0 — PASS | exit 1 — FAIL (a check line whose number does not recompute) |
| check_policy | exit 0 — PASS (0 decision lines) | exit 0 — PASS (0 decision lines) |

**Who wrote the checks and when they run:** the checks are separate scripts written before the work, with exit codes and printed reasons — they run outside the writer's session (`/check` and the runner call them on the run folder), not inside the head that produced the output.

**Why the bad report passing check_policy does not make it good:** each check covers exactly one rule. check_policy only looks at decision lines, and the bad report holds none — "0 decision lines" is not a verdict on the whole report. Three other rules catch it. A pass is never a general certificate; it is one rule holding.

**What a reviewer must see besides the changed lines:** the full repository — here, the recomputation comes from `company/`, so the numbers check reads the whole company folder, not the report alone. Judged without the repository, reviewers reject clean changes for problems that are not there.
