# SOLUTION — how the session 02 missions were solved

Every repo number below was produced by running a command against the repo files; the
practice-file answers come from `data/` (PRACTICE DATA - invented for training).
`check_s02.py` passes on this folder with 8/8.

Commands actually run (from the repo root, `business-factory/`):

- `wc -w factory/specs/weekly-report.spec.md` → `775 .../weekly-report.spec.md` (mission 4)
- `grep -c '^[0-9]*\. \[auto\]' factory/skills/offer-page/acceptance.md` → `6`,
  `grep -c '^[0-9]*\. \[reviewer\]' ...` → `4`, numbered items → `10` (mission 6)
- `diff factory/skills/offer-page/acceptance.before.md factory/skills/offer-page/acceptance.md`
  → only item 5 differs, gaining "headline numbers, the product line, and any written date,
  with no exceptions" (mission 6)
- the four checks on both fixtures (mission 7):
  - `python3 checks/check_old_refs.py tests/fixtures/good_report.md` → exit 0; on bad → exit 1
  - `python3 checks/check_claims.py tests/fixtures/good_report.md` → exit 0; on bad → exit 1
  - `python3 checks/check_numbers.py tests/fixtures/good_report.md` → exit 0; on bad → exit 1
  - `python3 checks/check_policy.py tests/fixtures/good_report.md` → exit 0
    ("PASS — all decisions follow policy (0 decision lines)"); on bad → exit 0 as well
    (the bad report holds no decision lines, so this one rule has nothing to catch)
- `RESULTS.md`, section "Before / after the brief fix": before = 1 of 3 runs passed their
  first version (rounds 2 · 2 · 1); after = 3 of 3 (rounds 1 · 1 · 1) (mission 4)

The practice missions (1, 2, 3, 5, 8) were solved by reading the practice files and
writing the model answers in `s02/` — one file per mission, named exactly as the
EXERCISE demands. Run the checker on this folder:

    python3 sessions/02-brief-and-acceptance/check_s02.py sessions/02-brief-and-acceptance/SOLUTION/s02
