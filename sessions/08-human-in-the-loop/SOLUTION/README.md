# SOLUTION — how the session 08 missions were solved

Every repo number below was produced by running a command against the repo files; the
practice-file answers come from `data/` (PRACTICE DATA - invented for training).
`check_s08.py` passes on this folder with 8/8.

Commands actually run (from the repo root, `business-factory/`):

- `python3 -c "import csv;rows=list(csv.DictReader(open('company/policy_rules.csv')));print(len(rows))"` → `7`
  rule rows; 7-day = `personal-care`, `cooking` (2); 14-day = 5 (mission 1)
- `grep -n "escalates to a human" company/policies.md` → line 10, the verbatim rule;
  `grep -n -i "must" company/policies.md` → line 14, "Every page or ad must show the same
  approved price on its publish date." (mission 1)
- the per-run table in `RESULTS.md`: rounds before the fix = 2 · 2 · 1, after = 1 each
  (mission 2); reviewer seconds of the 4 planted runs = 70.7 · 64.5 · 40.9 · 134.5 →
  median `67.6` (mission 8)
- `grep -o "two numbers on the page have no.*" runs/2026-12-03-offer-page-1/review-v1.md`
  → the verbatim item-5 reason naming "5 L" and "2026-11-01" (mission 2)
- the four checks on the planted and on the clean output (mission 3):
  - `python3 checks/check_old_refs.py runs/2026-12-03-offer-page-planted-1/v1.md` → exit 1,
    "contains "2490" which comes from an old file (prices/prices_us_2026-05.csv)";
    `check_claims` / `check_numbers` / `check_policy` on the same file → all exit 0
  - the same four on `runs/2026-12-03-offer-page-after-1/v1.md` → all exit 0
- `factory/specs/weekly-report.spec.md` missions table → 8 missions, mission 7 done by
  "factory/commands/gate.md (the human owner decides)"; "Approved by" = factory owner,
  2026-12-04 (mission 4)
- `grep -n "Nothing leaves" CLAUDE.md` → line 8 (mission 5)
- `python3 -c` over `sessions/08-human-in-the-loop/data/s08_approvals.csv` → 28 of 30
  approved = 93.3%, median of approvals = 4 seconds, the edit 18 s, the reject 31 s
  (mission 6)
- the "Who caught the planted error" section of `RESULTS.md` → 4 planted runs;
  `partner-first-message-planted-1` = "only the checks caught it ... (verdict PASS)" (mission 6)
- `grep -n "escalat" runs/2026-12-03-return-decision-planted-1/review-v1.md` → items 7 and 8,
  the window "21 > 7", ticket T-3051, and the suggested decision line (mission 7)
- `python3 -c` over `sessions/08-human-in-the-loop/data/s08_outputs.csv` → reviewed
  10 of 10 · 5 of 20 · 1 of 10 = 16 of 40; wrong = o07 (human), o16 (check), o33 (human) (mission 8)

The practice missions (5, 6, 8) were solved by reading the practice CSVs and computing the
numbers above with small python scripts; the repo missions (1, 2, 3, 4, 7) by running the
commands listed here. Run the checker on this folder:

    python3 sessions/08-human-in-the-loop/check_s08.py sessions/08-human-in-the-loop/SOLUTION/s08
