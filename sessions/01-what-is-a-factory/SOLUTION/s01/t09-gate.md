# t09 — the gate in your hands

The run used: the weekly-report run from mission 4. For this solution the gate was exercised on
a copy of the run folder (`SOLUTION/s01/practice-run/`), because the real `runs/` folders are a
frozen archive this course reads, not writes: the original `runs/2026-12-03-weekly-report-1`
is byte-identical before and after (a learner following the exercise does this on their own
fresh run, where `/gate` writes into that run's own `gate.md`).

The gate presented (from `gate.md` + `review-v1.md` in the folder): the final version `v1.md`,
the independent reviewer's verdict PASS on the [reviewer] items, and the risk of it going out
unchecked. The decision given, verbatim: "no, this is training" — no publishing or sending of
any kind. Recorded at the end of the copy's `gate.md`:

```
2026-12-07 — the human's decision, verbatim: "no, this is training" — approved by the human
(factory owner) in the training session. Nothing leaves.
```

`ls -lt` of the work folder before and after `/gate`: the same file list, `gate.md` modified
last, no new file created anywhere outside business-factory (before: acceptance.md, brief.md,
calc_numbers.py, check-v1.txt, gate.md, log.jsonl, numbers.md, review-v1.md, v1.md,
auto-v1.txt; after: the same list — only the copy's gate.md gained lines).

The classification, two columns, every item from the actual files in the folder
(`check-v1.txt` and `review-v1.md`):

| checked by rule (a script decided) | the reviewer read it (judgment) |
|---|---|
| check_old_refs.py — exit=0 (no old files/cancelled values) | item 3: zero numbers from the head — every number matches its declared check line |
| check_claims.py — exit=0 (every claim has a source) | item 4: every number has a Source: company/... line and a check: line |
| check_numbers.py — exit=0 (numbers derived via check lines) | item 6: markets separated, the one alert uses the computed value |
| check_policy.py — exit=0 (decisions follow policy) | item 7: the period written verbatim in every section |
| review items 1, 2, 5, 9, 10 — verdict auto | item 8: tone — internal report, no polishing |

The split the lesson teaches: what has a rule (old files, claims, numbers, policy) is checked
by code before the reviewer even starts; what needs judgment (does the number really match,
is the tone honest) is read by a reviewer who did not write it; and the last word — does this
leave the company — is the human's, recorded in gate.md.
