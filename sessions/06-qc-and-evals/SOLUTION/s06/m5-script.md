# Mission 5 — a script instead of a paragraph, and the outcome as the finish line

## The three versions of the check instruction

1. Paragraph: "Always double-check the numbers in the report before delivering."
2. Specific: "Open the report file, list every number in it, recompute each one from the `company/` file it cites (the CSV named on its Source line), and report any number the file does not reproduce."
3. Deterministic — the command that decides:

       python3 checks/check_numbers.py <report>

## The command on the two fixtures (run)

- `python3 checks/check_numbers.py tests/fixtures/good_report.md` → exit 0 (silent — every number recomputed clean).
- `python3 checks/check_numbers.py tests/fixtures/bad_report.md` → exit 1:
  `FAIL — the numbers have a problem: check: expenses.csv 2026-11 total_usd=2000000 — recompute gave 1806200. The number is not derived from the file.`

The same command, the same verdict, every time — this is what the paragraph version can never promise.

## The outcome line

You are done when `python3 checks/check_numbers.py <report>` exits 0 — not when you feel the report is right.

## Why the paragraph fails even when it is followed

The model is not deterministic — the same paragraph can produce different checking behavior in different runs — and it tries to please, so "double-check" tends to end as a confident "checked"; a command with an exit code ends as a fact.
