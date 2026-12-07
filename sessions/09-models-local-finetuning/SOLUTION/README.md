# Session 09 — how the solution was produced

Every mission was really executed in the repo, from the repo root. The commands and
what they gave (all numbers in the Answer standards come from these):

## Mission 1 — tokens and BPE

```
python3 sessions/09-models-local-finetuning/tools/tiny_bpe.py company/tone.md --merges 60 --probe "returns policy"
```

Gave: 499 chars / 85 words / 505 utf-8 bytes -> 282 tokens after 60 merges (vocab 316,
1.77 chars per token); first merge 's' + ' ' -> id 256 (count 10); probe "returns policy"
= 12 tokens, first piece 're', ids start [265, 116, ...]. The tool is deterministic
(ties break to the smaller pair IDs), so the same command always returns these numbers.
Output pasted in `s09/t01-tokens.md`.

## Mission 2 — the invented report

Wrote `s09/t02-invented-report.md` exactly as the exercise prescribes (2,000,000
invented + the check line), then:

```
python3 checks/check_numbers.py sessions/09-models-local-finetuning/SOLUTION/s09/t02-invented-report.md
python3 checks/check_claims.py     sessions/09-models-local-finetuning/SOLUTION/s09/t02-invented-report.md
```

Both exited 1. The numbers check: "recompute gave 1806200. The number is not derived
from the file." (1806200 is the real expenses.csv 2026-11 total). The claims check:
"claim without a source". Both FAIL blocks pasted verbatim in `s09/t02-hallucination.md`.

## Mission 3 — arithmetic by script

Ran the stdlib-csv script (embedded in the deliverable) over `company/expenses.csv`
month 2026-11 -> 1806200; wrote the analyst check line
`check: expenses.csv 2026-11 total_usd=1806200`; then
`python3 checks/check_numbers.py sessions/09-models-local-finetuning/SOLUTION/s09/t03-thinking.md`
-> "PASS — every number is derived from company/ files via check lines." (exit 0).
A companion artifact `s09/t03-proof-report.md` holds the minimal report form.

## Mission 4 — engine by the problem

`grep -c '^[a-z-]*=' factory/models.conf` -> 5 roles. The table cells come from
`factory/agents/routing.md` (tiers, the 3,000 USD rule, the one-tier promotion),
`factory/ROLES.md` (the reviewer must differ from the writer; nothing here is
fine-tuned) and `factory/delegation/local.md` ($0 per token, more FAIL rounds).

## Mission 5 — what stays home

Row counts by csv.DictReader: customers 1800, staff 120, support_tickets 120. Private
columns read from the headers (name, email, ...). Policy choices quote
`factory/delegation/local.md` (air-gapped, $0 per token, mechanical roles first, never
the reviewer) and the override order in `tools/run_line.py` / `factory/ROLES.md`.

## Mission 6 — the on-device plan

Counts from `company/support_tickets.csv`: total 120, categories
[acs 5, cooking 10, kitchen-small 57, personal-care 15, refrigerators 9, tvs 10,
washers 14], resolved 89 / open 31. The 500+ checked-examples bar is the Fine-tuning
section of `factory/ROLES.md`. Size math:

```
python3 sessions/09-models-local-finetuning/tools/edge_math.py --params 270000000
```

-> 540.0 MB (16 bits) / 270.0 MB (8) / 135.0 MB (4) / 67.5 MB (2); 16 bits -> 2 bits
makes the file 8 times smaller. Output pasted in `s09/t06-finetune-edge.md`.

## Verification

`python3 sessions/09-models-local-finetuning/check_s09.py SOLUTION/s09` prints PASS
on all six missions and exits 0; on an empty or missing folder it exits 1.
