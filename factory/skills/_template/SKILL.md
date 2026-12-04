---
name: new-line-template
line: new-line template — copy it with /new-line and fill it in
---

# Line <line-name> (<section: finance/ops/HR/sales…>)

## Goal
<what this line produces every week, in one line>

## Inputs
- `company/<file.csv or md>` — <what is in it and why it is needed>

## Steps
1. The coordinator writes brief.md: <the task verbatim>.
2. Agent `<analyst if there are numbers, otherwise write writer>`: <what exactly>.
3. Agent `writer` writes `v1.md`: <the format and the rules>.
4. The checks: `check_old_refs` + `check_claims` + `check_numbers` → check-v1.txt.
5. Agent `reviewer` → review-v1.md.
6. If FAIL → v2.md and another round (capped at 3).
7. gate.md: <who must approve and what may not happen without them>.

## Acceptance
- <executable check 1>
- <content condition 2>
- `checks/check_run.py` returns PASS.

## Handoffs
main ← <analyst?> ← writer ← checks ← reviewer ← human gate.
